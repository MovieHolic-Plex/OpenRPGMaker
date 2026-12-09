import math
import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in RAMPS.values()
    for rgba in cols
}


def pset(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        pset(img, x, y, rgba)


def outline_4(img, core_coords, outline_rgba, overwrite_set=None):
    w, h = img.size
    core_set = set(core_coords)
    for cx, cy in core_set:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core_set:
                cur = img.getpixel((nx, ny))
                if cur[3] == 0 or (overwrite_set is not None and cur in overwrite_set):
                    img.putpixel((nx, ny), outline_rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_acorn_postbox():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    asphalt = RAMPS["asphalt"]
    soil = RAMPS["soil"]
    foliage = RAMPS["foliage"]
    orange = RAMPS["orange"]
    wood = RAMPS["wood"]
    red = RAMPS["red"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]

    # 1. Ground contact shadow (opaque dark pixels only)
    hline(img, 11, 20, 42, asphalt[1])
    hline(img, 9, 22, 43, asphalt[1])
    hline(img, 12, 19, 43, asphalt[0])
    hline(img, 8, 23, 44, asphalt[1])
    hline(img, 10, 21, 44, asphalt[0])
    hline(img, 9, 22, 45, asphalt[1])
    hline(img, 12, 19, 45, asphalt[0])
    hline(img, 12, 19, 46, asphalt[1])

    # 2. Forked oak twig post (cradling bottom of acorn)
    trunk_rows = {
        45: [(12, 0), (13, 0), (14, 0), (15, 0), (16, 0), (17, 0), (18, 0), (19, 0)],
        44: [(11, 0), (12, 4), (13, 4), (14, 3), (15, 3), (16, 2), (17, 2), (18, 1), (19, 1), (20, 0)],
        43: [(12, 0), (13, 4), (14, 4), (15, 3), (16, 2), (17, 2), (18, 1), (19, 0)],
        42: [(13, 0), (14, 4), (15, 3), (16, 3), (17, 1), (18, 0)],
        41: [(13, 0), (14, 5), (15, 4), (16, 2), (17, 1), (18, 0)],
        40: [(13, 0), (14, 4), (15, 3), (16, 2), (17, 2), (18, 1), (19, 0)],
        39: [(13, 0), (14, 4), (15, 3), (16, 2), (17, 0), (18, 3), (19, 2), (20, 0)],
        38: [(13, 0), (14, 5), (15, 3), (16, 2), (17, 0), (18, 0), (19, 4), (20, 0)],
        37: [(13, 0), (14, 4), (15, 4), (16, 3), (17, 1), (18, 0), (19, 0)],
        36: [(12, 0), (13, 4), (14, 4), (15, 3), (16, 2), (17, 1), (18, 0)],
        35: [(11, 0), (12, 4), (13, 5), (14, 3), (15, 2), (16, 2), (17, 3), (18, 1), (19, 0)],
        34: [(10, 0), (11, 4), (12, 5), (13, 3), (14, 2), (15, 1), (16, 1), (17, 3), (18, 2), (19, 1), (20, 0)],
        33: [
            (9, 0), (10, 4), (11, 5), (12, 3), (13, 2), (14, 1),
            (17, 2), (18, 3), (19, 2), (20, 1), (21, 0),
        ],
        32: [
            (8, 0), (9, 4), (10, 5), (11, 3), (12, 2), (13, 0),
            (18, 0), (19, 3), (20, 2), (21, 1), (22, 0),
        ],
        31: [
            (7, 0), (8, 4), (9, 5), (10, 3), (11, 0),
            (20, 0), (21, 3), (22, 2), (23, 0),
        ],
        30: [
            (6, 0), (7, 4), (8, 3), (9, 0),
            (21, 0), (22, 3), (23, 1), (24, 0),
        ],
        29: [
            (6, 0), (7, 5), (8, 0),
            (22, 0), (23, 3), (24, 0),
        ],
        28: [(7, 0), (23, 0)],
    }
    for y, cols in trunk_rows.items():
        for x, idx in cols:
            pset(img, x, y, soil[idx])

    # Small oak leaf sprout on the left twig tip
    leaf_pixels = [
        (3, 28, 0), (4, 28, 0),
        (2, 29, 0), (3, 29, 6), (4, 29, 5), (5, 29, 0),
        (3, 30, 0), (4, 30, 4), (5, 30, 3),
        (4, 31, 0), (5, 31, 0),
    ]
    for x, y, idx in leaf_pixels:
        pset(img, x, y, foliage[idx])

    # 3. Amber acorn postbox body (no wide dark band across middle)
    nut_spans = {
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (7, 24),
        24: (7, 24),
        25: (8, 23),
        26: (8, 23),
        27: (9, 22),
        28: (10, 21),
        29: (11, 20),
        30: (12, 19),
        31: (14, 17),
        32: (15, 16),
    }
    for y, (x0, x1) in nut_spans.items():
        if y == 32:
            for x in range(x0, x1 + 1):
                pset(img, x, y, orange[0])
            continue
        prev_x0, prev_x1 = nut_spans.get(y + 1, (16, 15))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or x < prev_x0 or x > prev_x1:
                pset(img, x, y, orange[0])
                continue
            t = (x - x0) / span
            if t < 0.14:
                shade = 3
            elif t < 0.32:
                shade = 5 if (17 <= y <= 21 and x in (10, 11)) else 4
            elif t < 0.56:
                shade = 4 if y <= 22 else 3
            elif t < 0.77:
                shade = 3 if y <= 19 else 2
            else:
                shade = 1
            if y >= 29:
                shade = max(1, shade - 1)
            # Subtle vertical nut rib texture
            if x == 15 and 18 <= y <= 27:
                shade = max(2, shade - 1)
            pset(img, x, y, orange[shade])

    # 4. Small mail slot placed low and small on the left-front side
    pset(img, 10, 24, orange[2])
    pset(img, 11, 24, orange[5])
    pset(img, 12, 24, orange[4])
    pset(img, 13, 24, orange[2])

    pset(img, 9, 25, orange[0])
    pset(img, 10, 25, ink[0])
    pset(img, 11, 25, ink[0])
    pset(img, 12, 25, ink[0])
    pset(img, 13, 25, orange[0])

    pset(img, 10, 26, orange[5])
    pset(img, 11, 26, orange[5])
    pset(img, 12, 26, orange[4])
    pset(img, 13, 26, orange[3])

    # 5. Little red mailbox flag on the right side
    hline(img, 26, 30, 16, red[0])
    pset(img, 26, 17, red[0])
    pset(img, 27, 17, red[5])
    pset(img, 28, 17, red[4])
    pset(img, 29, 17, red[4])
    pset(img, 30, 17, red[0])

    pset(img, 26, 18, red[0])
    pset(img, 27, 18, red[4])
    pset(img, 28, 18, red[3])
    pset(img, 29, 18, red[3])
    pset(img, 30, 18, red[0])

    pset(img, 26, 19, red[0])
    pset(img, 27, 19, red[4])
    hline(img, 28, 30, 19, red[0])

    for y in (20, 21, 22):
        pset(img, 26, y, red[0])
        pset(img, 27, y, red[3])
        pset(img, 28, y, red[0])

    pset(img, 25, 23, red[0])
    pset(img, 26, 23, yellow[4])
    pset(img, 27, 23, red[2])
    pset(img, 28, 23, red[0])
    hline(img, 25, 27, 24, red[0])

    # 6. Broad brown scaly acorn cap as 3/4 top-down roof
    y_top_map = {}
    y_bot_map = {}
    for x in range(4, 28):
        if x in (4, 27):
            y_top_map[x], y_bot_map[x] = 9, 13
        elif x in (5, 26):
            y_top_map[x], y_bot_map[x] = 8, 14
        elif x in (6, 25):
            y_top_map[x], y_bot_map[x] = 7, 14
        elif x in (7, 24):
            y_top_map[x], y_bot_map[x] = 7, 15
        elif x in (8, 9, 10, 21, 22, 23):
            y_top_map[x], y_bot_map[x] = 6, 15
        else:
            y_top_map[x], y_bot_map[x] = 5, 16

    for x in range(4, 28):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        for y in range(yt, yb + 1):
            if x in (4, 27) or y == yt or y == yb:
                pset(img, x, y, wood[0])
                continue
            dist = math.hypot((x - 10.0) / 1.25, (y - 7.5) / 0.95)
            if dist < 4.0:
                base = 5
            elif dist < 7.8:
                base = 4
            elif dist < 11.5:
                base = 3
            elif dist < 15.0:
                base = 2
            else:
                base = 1

            if y == yb - 1:
                rim_shade = min(5, base) if x < 18 else max(2, base)
                pset(img, x, y, wood[rim_shade])
                continue

            row_group = y // 2
            sx = (x + (row_group % 2) * 2) % 4
            sy = y % 2
            if sy == 0:
                if sx in (1, 2):
                    shade = min(6, base + 1)
                elif sx == 0:
                    shade = base
                else:
                    shade = max(1, base - 1)
            else:
                if sx == 1:
                    shade = base
                elif sx == 2:
                    shade = max(1, base - 1)
                else:
                    shade = max(1, base - 2)
            pset(img, x, y, wood[shade])

    # Curved woody stem on top of the cap crown
    stem_pixels = [
        (17, 1, 0), (18, 1, 0), (19, 1, 0),
        (16, 2, 0), (17, 2, 5), (18, 2, 3), (19, 2, 0),
        (15, 3, 0), (16, 3, 5), (17, 3, 3), (18, 3, 0),
        (14, 4, 0), (15, 4, 5), (16, 4, 4), (17, 4, 2), (18, 4, 0),
        (14, 5, 1), (15, 5, 4), (16, 5, 3), (17, 5, 1),
    ]
    for x, y, idx in stem_pixels:
        pset(img, x, y, wood[idx])

    return img


def draw_birch_sled():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    asphalt = RAMPS["asphalt"]
    white = RAMPS["white"]
    soil = RAMPS["soil"]
    foliage = RAMPS["foliage"]
    green = RAMPS["green"]
    straw = RAMPS["straw"]

    shadow_set = {asphalt[0], asphalt[1]}

    # 1. Ground contact shadows (opaque dark ramp pixels)
    hline(img, 2, 6, 8, asphalt[1])
    hline(img, 3, 5, 8, asphalt[0])

    hline(img, 5, 35, 14, asphalt[1])
    hline(img, 7, 33, 14, asphalt[0])
    hline(img, 8, 32, 15, asphalt[1])

    hline(img, 41, 45, 12, asphalt[0])
    hline(img, 41, 45, 13, asphalt[1])

    # 2. Far curved white birch runner (rear tail + front upward bow)
    far_runner = {
        (2, 5): white[6],
        (3, 6): white[5], (4, 6): soil[0], (5, 6): white[5], (6, 6): white[4], (7, 6): white[4], (8, 6): white[3],
        (3, 7): white[3], (4, 7): white[2], (5, 7): white[2], (6, 7): white[2], (7, 7): white[2], (8, 7): white[2],
        (28, 6): white[4], (29, 6): white[5], (30, 6): soil[0], (31, 6): white[5],
        (28, 7): white[2], (29, 7): white[2], (30, 7): white[2], (31, 7): white[2],
        (32, 5): white[5], (32, 6): white[3],
        (33, 4): white[6], (33, 5): white[3],
        (34, 3): white[6], (34, 4): white[4],
        (35, 2): white[6], (35, 3): white[4],
        (29, 5): white[3],
    }
    for (x, y), col in far_runner.items():
        pset(img, x, y, col)
    outline_4(img, far_runner.keys(), white[0], overwrite_set=shadow_set)

    # 3. Flat seat made of 6 large woven green leaves + forked rear tip + birch front bar
    seat_pixels = {}

    for x in range(5, 29):
        for y in range(3, 9):
            # Forked rear tip cutout & outer leaf-edge scallops
            if x == 5 and y not in (3, 8):
                continue
            if x in (6, 7) and y not in (3, 4, 7, 8):
                continue
            if x == 8 and y == 6:
                continue
            if x >= 9 and y == 8:
                continue
            if x in (12, 19, 26) and y == 3:
                continue
            seat_pixels[(x, y)] = foliage[4]

    # Paint 6 distinct crisscrossing woven leaves with central veins & dark overlap creases
    for (x, y) in list(seat_pixels.keys()):
        if x <= 12 and y <= 5:
            # Leaf 1: Rear-top fork leaf (warm foliage green)
            if (x, y) in ((6, 3), (7, 3), (8, 4), (9, 4), (10, 4), (11, 5)):
                col = foliage[6]
            elif y == 3 or (y == 4 and x >= 10):
                col = foliage[5]
            elif x == 12 or (y == 5 and x >= 9):
                col = foliage[1]
            else:
                col = foliage[4]
        elif x <= 13 and y >= 5:
            # Leaf 2: Rear-bottom fork leaf weaving up-right (emerald green)
            if (x, y) in ((6, 8), (7, 7), (8, 7), (9, 7), (10, 6), (11, 6), (12, 5)):
                col = green[5]
            elif (x, y) in ((9, 6), (10, 5), (11, 5)):
                col = green[4]
            elif x == 13:
                col = green[1]
            elif y >= 7:
                col = green[2]
            else:
                col = green[3]
        elif 13 <= x <= 20 and (y <= 4 or (y == 5 and x <= 18)):
            # Leaf 3: Mid-top broad leaf weaving down-right (emerald green)
            if (x, y) in ((14, 3), (15, 3), (16, 4), (17, 4), (18, 5)):
                col = green[5]
            elif x == 13:
                col = green[1]
            elif y == 3 or (y == 4 and x >= 18):
                col = green[4]
            else:
                col = green[3]
        elif 14 <= x <= 21 and y >= 5:
            # Leaf 4: Mid-bottom broad leaf weaving up-right (warm foliage green)
            if (x, y) in ((14, 6), (15, 6), (16, 5), (17, 5), (18, 5)):
                col = foliage[1]
            elif (x, y) in ((15, 7), (16, 7), (17, 6), (18, 6), (19, 6), (20, 5)):
                col = foliage[6]
            elif x == 21:
                col = foliage[2]
            elif y == 5 or (y == 6 and x >= 17):
                col = foliage[5]
            else:
                col = foliage[3]
        elif 20 <= x <= 28 and (y <= 4 or (y == 5 and x <= 26)):
            # Leaf 5: Front-top broad leaf weaving down-right (warm foliage green)
            if (x, y) in ((21, 3), (22, 3), (23, 4), (24, 4), (25, 5), (26, 5)):
                col = foliage[6]
            elif x == 20:
                col = foliage[1]
            elif y == 3 or (y == 4 and x >= 25):
                col = foliage[5]
            else:
                col = foliage[4]
        else:
            # Leaf 6: Front-bottom broad leaf weaving up-right (emerald green)
            if (x, y) in ((21, 6), (22, 6), (23, 5), (24, 5), (25, 5), (26, 5)):
                col = green[1]
            elif (x, y) in ((22, 7), (23, 7), (24, 6), (25, 6), (26, 6), (27, 5)):
                col = green[5]
            elif y == 7:
                col = green[2]
            else:
                col = green[4]
        seat_pixels[(x, y)] = col

    for (x, y), col in seat_pixels.items():
        pset(img, x, y, col)
    outline_4(img, seat_pixels.keys(), foliage[0], overwrite_set=shadow_set)

    # Birch front frame rail & straw lashings anchoring the woven leaf seat
    front_rail = {
        (29, 3): white[6],
        (29, 4): straw[4],
        (29, 5): white[5],
        (29, 6): white[4],
        (29, 7): straw[3],
    }
    for (x, y), col in front_rail.items():
        pset(img, x, y, col)
    outline_4(img, front_rail.keys(), white[0], overwrite_set=shadow_set)

    # Rear straw binding stitches on leaf frame
    pset(img, 10, 4, straw[4])
    pset(img, 10, 7, straw[3])

    # 4. Near curved white birch runner + 3 vertical birch struts (with open windows between)
    near_runner = {}
    for sx in (10, 19, 28):
        near_runner[(sx, 9)] = white[5]
        near_runner[(sx, 10)] = white[4]
        near_runner[(sx, 11)] = white[5]

    near_runner[(5, 11)] = white[6]
    near_runner[(6, 11)] = white[6]
    near_runner[(6, 12)] = white[3]

    for x in range(7, 35):
        near_runner[(x, 12)] = soil[0] if x in (9, 16, 24, 31) else white[6]
        near_runner[(x, 13)] = white[3] if x < 26 else white[2]

    near_bow = {
        (35, 11): white[6], (35, 12): white[3],
        (36, 10): white[6], (36, 11): white[3],
        (37, 9): white[6], (37, 10): soil[0],
        (38, 7): white[6], (38, 8): white[5], (38, 9): white[3],
        (39, 6): white[6], (39, 7): white[4],
    }
    near_runner.update(near_bow)

    for (x, y), col in near_runner.items():
        pset(img, x, y, col)
    outline_4(img, near_runner.keys(), white[0], overwrite_set=shadow_set)

    # 5. Single white birch handgrip crossbar across the raised nose
    handgrip = {
        (35, 2): white[6],
        (36, 3): white[6], (35, 3): white[4],
        (37, 4): white[6], (36, 4): white[4],
        (38, 5): white[6], (37, 5): white[4],
        (39, 6): white[6], (38, 6): white[4],
    }
    for (x, y), col in handgrip.items():
        pset(img, x, y, col)
    outline_4(img, handgrip.keys(), white[0], overwrite_set=shadow_set)

    # 6. Braided rope pull at the front (tied to both bows, forming a forward pull loop)
    rope = {
        (37, 3): straw[5],
        (38, 4): straw[3],
        (39, 4): straw[5],
        (40, 5): straw[4],
        (41, 6): straw[5],
        (40, 7): straw[4],
        (41, 7): straw[3],
        (42, 6): straw[5],
        (43, 6): straw[4],
        (44, 7): straw[5],
        (45, 8): straw[4],
        (45, 9): straw[5],
        (45, 10): straw[3],
        (44, 11): straw[4],
        (43, 11): straw[2],
        (42, 11): straw[4],
        (41, 10): straw[2],
        (41, 9): straw[4],
        (41, 8): straw[2],
    }
    for (x, y), col in rope.items():
        pset(img, x, y, col)
    outline_4(img, rope.keys(), straw[0], overwrite_set=shadow_set)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-acorn-postbox", (32, 48), draw_acorn_postbox()),
        ("fa-elven-birch-sled", (48, 16), draw_birch_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()