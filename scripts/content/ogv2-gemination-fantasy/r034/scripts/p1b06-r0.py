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


PALETTE = {k: [(*hex_to_rgb(c), 255) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for v in PALETTE_HEX.values() for c in v}


def C(ramp, idx):
    return PALETTE[ramp][idx]


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)


def line_px(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def is_interior(mask, x, y):
    return (
        (x - 1, y) in mask
        and (x + 1, y) in mask
        and (x, y - 1) in mask
        and (x, y + 1) in mask
    )


def build_maple_leaf_kite():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Grass patch & tufted blades beneath the kite and curled tail
    grass_mask = set()
    grass_rows = {
        11: [(2, 7), (19, 24)],
        12: [(1, 25)],
        13: [(1, 26)],
        14: [(2, 26)],
        15: [(2, 25)],
        16: [(3, 25), (27, 29)],
        17: [(4, 29)],
        18: [(4, 30)],
        19: [(5, 30)],
        20: [(5, 30)],
        21: [(3, 29)],
        22: [(2, 29)],
        23: [(2, 29)],
        24: [(2, 28)],
        25: [(2, 28)],
        26: [(3, 28)],
        27: [(4, 27)],
        28: [(5, 26)],
        29: [(7, 25)],
        30: [(11, 23)],
    }
    for y, spans in grass_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                grass_mask.add((x, y))

    for x, y in grass_mask:
        if not is_interior(grass_mask, x, y):
            put(img, x, y, C("foliage", 0))
        else:
            val = (x * 3 + y * 5) % 7
            if y < 16 and x < 12:
                col = C("lawn", 4 if val < 3 else 3)
            elif val == 0:
                col = C("foliage", 2)
            elif val in (1, 2):
                col = C("lawn", 1)
            elif val in (3, 4):
                col = C("lawn", 2)
            else:
                col = C("lawn", 3)
            put(img, x, y, col)

    # Small protruding grass blades around perimeter for clear turf texture
    blades = [
        (2, 11, 4), (3, 10, 5), (24, 11, 3), (25, 12, 4),
        (28, 16, 4), (29, 17, 3), (2, 22, 4), (3, 21, 5),
        (15, 20, 4), (16, 21, 5), (27, 24, 3), (14, 29, 2),
    ]
    for bx, by, shade in blades:
        put(img, bx, by, C("foliage", 0))
        put(img, bx, by + 1, C("lawn", shade))

    # 2. Broad 5-lobed red maple-leaf kite mask (3/4 foreshortened plane)
    leaf_rows = {
        2: [(13, 13)],
        3: [(12, 14)],
        4: [(11, 15)],
        5: [(9, 17)],
        6: [(3, 4), (10, 16), (22, 23)],
        7: [(2, 6), (10, 16), (20, 24)],
        8: [(3, 8), (11, 15), (18, 23)],
        9: [(2, 24)],
        10: [(3, 23)],
        11: [(4, 22)],
        12: [(6, 20)],
        13: [(4, 22)],
        14: [(3, 23)],
        15: [(4, 22)],
        16: [(6, 20)],
        17: [(7, 11), (15, 19)],
    }
    leaf_mask = set()
    for y, spans in leaf_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                leaf_mask.add((x, y))

    # Contact shadow & raised front-edge thickness under the leaf on the grass
    for x, y in leaf_mask:
        if (x, y + 1) not in leaf_mask:
            put(img, x, y + 1, C("maple", 0))
            if (x, y + 2) in grass_mask:
                put(img, x, y + 2, C("foliage", 0))
            if (x + 1, y + 2) in grass_mask:
                put(img, x + 1, y + 2, C("ink", 0))

    # Render maple leaf body with top-left lighting & radial tension creases
    for x, y in sorted(leaf_mask, key=lambda p: (p[1], p[0])):
        if not is_interior(leaf_mask, x, y):
            put(img, x, y, C("maple", 0))
        else:
            light = (13 - x) * 0.7 + (10 - y) * 1.0
            # Slight dome bulge between spars
            dist_center = abs(x - 13) + abs(y - 10)
            if light > 6.5:
                col = C("red", 4)
            elif light > 2.5:
                col = C("red", 3)
            elif light > -1.5:
                col = C("maple", 4)
            elif light > -5.5:
                col = C("maple", 3)
            else:
                col = C("maple", 2)

            # Subtle taut leaf creases radiating toward lower lobes
            if (x, y) in {(8, 13), (9, 14), (8, 15), (18, 13), (17, 14), (18, 15)}:
                col = C("maple", 2)
            elif (x, y) in {(12, 4), (12, 5), (5, 8), (6, 8), (5, 14)}:
                col = C("maple", 5)

            # Frontmost inner row shaded darker for 3/4 curl thickness
            if (x, y + 1) not in leaf_mask or not is_interior(leaf_mask, x, y + 1):
                if y >= 15:
                    col = C("maple", 1)
            put(img, x, y, col)

    # 3. Crossed pale twig spars on top (face-down kite back frame)
    # Drop shadow from spars onto red leaf
    for y in range(4, 17):
        if (15, y) in leaf_mask and is_interior(leaf_mask, 15, y):
            put(img, 15, y, C("maple", 1))
    for x in range(4, 23):
        sy = 8 if 7 <= x <= 19 else 9
        if (x, sy + 2) in leaf_mask and is_interior(leaf_mask, x, sy + 2):
            put(img, x, sy + 2, C("maple", 1))

    # Horizontal bowed cross-spar
    for x in range(2, 25):
        sy = 8 if 7 <= x <= 19 else 9
        if x in (2, 24):
            put(img, x, sy, C("straw", 0))
            put(img, x, sy + 1, C("straw", 0))
        else:
            top_c = C("cream", 5) if x < 17 else C("cream", 4)
            bot_c = C("straw", 2) if x < 16 else C("straw", 1)
            put(img, x, sy, top_c)
            put(img, x, sy + 1, bot_c)

    # Vertical central spine twig (slightly organic curve + knot)
    for y in range(2, 20):
        sx = 13
        if y in (2, 19):
            put(img, sx, y, C("straw", 0))
            put(img, sx + 1, y, C("straw", 0))
        else:
            left_c = C("cream", 5) if y < 13 else C("cream", 4)
            right_c = C("straw", 2) if y < 12 else C("straw", 1)
            put(img, sx, y, left_c)
            put(img, sx + 1, y, right_c)
    # Small organic twig knot
    put(img, 12, 6, C("straw", 2))

    # Corner & center twine lashings holding leaf to spars
    put(img, 3, 9, C("cream", 6))
    put(img, 23, 9, C("cream", 5))
    put(img, 13, 3, C("cream", 6))
    put(img, 13, 17, C("cream", 6))
    put(img, 14, 17, C("straw", 3))
    # Crossed center lashing
    put(img, 13, 8, C("cream", 6))
    put(img, 14, 8, C("straw", 4))
    put(img, 13, 9, C("straw", 4))
    put(img, 14, 9, C("cream", 6))
    put(img, 12, 8, C("straw", 0))
    put(img, 15, 9, C("straw", 0))

    # 4. Curled tail string sweeping across the grass
    tail_pts = [
        (13, 19), (12, 20), (11, 21), (9, 22), (8, 24),
        (10, 26), (13, 27), (16, 27), (19, 26), (21, 25),
        (24, 24), (27, 22), (28, 20), (28, 18), (27, 17),
        (25, 17), (25, 19), (26, 19),
    ]
    for i in range(len(tail_pts) - 1):
        x0, y0 = tail_pts[i]
        x1, y1 = tail_pts[i + 1]
        line_px(img, x0, y0 + 1, x1, y1 + 1, C("foliage", 0))
    for i in range(len(tail_pts) - 1):
        x0, y0 = tail_pts[i]
        x1, y1 = tail_pts[i + 1]
        col = C("cream", 5) if i < 9 else C("cream", 4)
        line_px(img, x0, y0, x1, y1, col)
    put(img, 26, 19, C("straw", 0))

    # Helper to draw a plump 3/4 ribbon bow along the tail
    def draw_bow(cx, cy):
        # Contact shadow under bow
        for sx in range(cx - 4, cx + 5):
            for sy in range(cy + 1, cy + 4):
                if abs(sx - cx) >= 1:
                    put(img, sx, sy + 1, C("ink", 0))

        bow_mask = set()
        # Left wing loop
        for dx, y_span in [(-4, (-2, 2)), (-3, (-2, 2)), (-2, (-1, 1))]:
            for dy in range(y_span[0], y_span[1] + 1):
                bow_mask.add((cx + dx, cy + dy))
        # Right wing loop
        for dx, y_span in [(2, (-1, 1)), (3, (-2, 2)), (4, (-2, 2))]:
            for dy in range(y_span[0], y_span[1] + 1):
                bow_mask.add((cx + dx, cy + dy))
        # Center knot
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                bow_mask.add((cx + dx, cy + dy))
        # Ribbon tails
        bow_mask.update({
            (cx - 2, cy + 2), (cx - 2, cy + 3), (cx - 3, cy + 3),
            (cx + 2, cy + 2), (cx + 2, cy + 3), (cx + 3, cy + 3),
        })

        # Outline around bow
        outline_pts = set()
        for bx, by in bow_mask:
            for nx, ny in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
                if (nx, ny) not in bow_mask:
                    outline_pts.add((nx, ny))
        for ox, oy in outline_pts:
            put(img, ox, oy, C("yellow", 0))

        # Shade bow loops & knot
        for bx, by in bow_mask:
            dx = bx - cx
            dy = by - cy
            if abs(dx) <= 1 and abs(dy) <= 1:
                # Center knot
                if dx <= 0 and dy <= 0:
                    put(img, bx, by, C("yellow", 5))
                elif dx == 1 and dy == 1:
                    put(img, bx, by, C("yellow", 1))
                else:
                    put(img, bx, by, C("yellow", 3))
            elif dy >= 2:
                # Ribbon tails
                put(img, bx, by, C("yellow", 3 if dx < 0 else 2))
            else:
                # Wing loops
                if dx < 0:
                    if dy < 0:
                        put(img, bx, by, C("yellow", 5 if dx == -3 else 4))
                    elif dy == 0 and dx == -2:
                        put(img, bx, by, C("yellow", 1))
                    else:
                        put(img, bx, by, C("yellow", 3 if dy == 0 else 2))
                else:
                    if dy < 0:
                        put(img, bx, by, C("yellow", 4 if dx == 3 else 3))
                    elif dy == 0 and dx == 2:
                        put(img, bx, by, C("yellow", 1))
                    else:
                        put(img, bx, by, C("yellow", 2 if dy == 0 else 1))

    draw_bow(8, 24)
    draw_bow(21, 25)

    return img


def build_button_treadle_machine():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under legs and treadle
    hline(img, 3, 28, 30, C("ink", 0))
    hline(img, 2, 29, 29, C("ink", 0))
    hline(img, 3, 9, 28, C("ink", 1))
    hline(img, 22, 28, 28, C("ink", 1))
    put(img, 2, 29, C("ink", 1))
    put(img, 29, 29, C("ink", 1))
    put(img, 3, 30, C("ink", 1))
    put(img, 28, 30, C("ink", 1))

    # 2. Back legs & iron/wood treadle assembly underneath table
    # Back legs
    rect(img, 7, 23, 9, 27, C("darkwood", 0))
    vline(img, 8, 24, 26, C("darkwood", 2))
    rect(img, 22, 23, 24, 27, C("darkwood", 0))
    vline(img, 23, 24, 26, C("darkwood", 1))

    # Treadle crossbar & angled foot-pedal lattice
    hline(img, 6, 25, 26, C("steel", 0))
    hline(img, 7, 24, 25, C("steel", 2))
    rect(img, 11, 25, 20, 28, C("steel", 0))
    for tx in range(12, 20):
        put(img, tx, 26, C("steel", 4 if tx % 2 == 0 else 1))
        put(img, tx, 27, C("steel", 3 if tx % 2 == 0 else 1))
    # Pitman drive belt rising on the right toward the button flywheel
    vline(img, 25, 23, 26, C("wood", 2))

    # Front sturdy rough-bark legs
    rect(img, 3, 23, 6, 29, C("darkwood", 0))
    vline(img, 4, 24, 28, C("wood", 3))
    vline(img, 5, 24, 28, C("darkwood", 3))
    put(img, 4, 26, C("wood", 4))

    rect(img, 25, 23, 28, 29, C("darkwood", 0))
    vline(img, 26, 24, 28, C("wood", 2))
    vline(img, 27, 24, 28, C("darkwood", 2))
    put(img, 27, 27, C("darkwood", 1))

    # 3. Low bark table (3/4 top plane y:12..19 + gnarled bark front face y:20..23)
    # Tabletop top plane
    top_spans = {
        12: (3, 28),
        13: (2, 29),
        14: (2, 29),
        15: (1, 30),
        16: (1, 30),
        17: (1, 30),
        18: (1, 30),
        19: (2, 29),
    }
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 12 or x == x1 or x == x2:
                put(img, x, y, C("wood", 0))
            else:
                # Warm split-cedar wood grain top plane lit from top-left
                if y == 13:
                    col = C("cedar", 5 if x < 18 else 4)
                elif y == 19:
                    col = C("cedar", 5 if x < 16 else 4)
                else:
                    base = 4 if (x + y * 2) < 44 else 3
                    if (x + y * 3) % 7 == 0:
                        base -= 1
                    elif (x * 2 + y) % 11 == 0 and x < 15:
                        base = 5
                    col = C("cedar", base)
                put(img, x, y, col)

    # Rough fissured bark front apron (y:20..23)
    apron_spans = {
        20: (1, 30),
        21: (1, 30),
        22: (1, 30),
        23: (2, 29),
    }
    for y, (x1, x2) in apron_spans.items():
        for x in range(x1, x2 + 1):
            if y == 23 or x == x1 or x == x2:
                put(img, x, y, C("darkwood", 0))
            elif y == 20 and x % 4 == 0:
                put(img, x, y, C("darkwood", 1))
            else:
                # Vertical rugged bark ridges
                ridge = x % 4
                if ridge == 1:
                    col = C("wood", 3 if x < 16 else 2)
                elif ridge == 2:
                    col = C("darkwood", 4 if y == 20 else 3)
                elif ridge == 3:
                    col = C("darkwood", 2)
                else:
                    col = C("darkwood", 1)
                put(img, x, y, col)

    # Belt slot & cast shadow of machine on tabletop
    hline(img, 7, 26, 18, C("cedar", 1))
    hline(img, 8, 25, 17, C("wood", 2))
    put(img, 25, 15, C("darkwood", 0))
    put(img, 26, 15, C("darkwood", 0))
    vline(img, 26, 13, 15, C("straw", 2))

    # 4. Sewing machine flat bed & steel throat plate
    rect(img, 7, 14, 24, 17, C("green", 0))
    hline(img, 8, 23, 15, C("green", 3))
    hline(img, 8, 16, 15, C("green", 4))
    hline(img, 8, 23, 16, C("green", 2))
    hline(img, 17, 23, 16, C("green", 1))
    # Steel throat plate under needle
    hline(img, 8, 12, 15, C("steel", 5))
    hline(img, 8, 12, 16, C("steel", 3))

    # 5. Pink petal resting under the needle arm and draping forward onto the table
    petal_rows = {
        13: (5, 9),
        14: (3, 12),
        15: (4, 13),
        16: (3, 13),
        17: (4, 11),
        18: (5, 9),
    }
    petal_mask = set()
    for y, (x1, x2) in petal_rows.items():
        for x in range(x1, x2 + 1):
            petal_mask.add((x, y))
    # Cleft notch on outer left petal tip
    petal_mask.discard((3, 15))

    for x, y in petal_mask:
        if not is_interior(petal_mask, x, y):
            put(img, x, y, C("pink", 0))
        else:
            if x <= 6 and y <= 15:
                put(img, x, y, C("pink", 5))
            elif x <= 8 and y <= 16:
                put(img, x, y, C("pink", 4))
            elif 9 <= x <= 10 and y <= 15:
                # Soft shadow under needle head
                put(img, x, y, C("pink", 2))
            else:
                put(img, x, y, C("pink", 3))
    # Subtle petal highlight & white stitch line
    put(img, 5, 14, C("pink", 5))
    put(img, 6, 16, C("pink", 4))
    put(img, 10, 15, C("white", 6))
    put(img, 12, 15, C("white", 5))

    # 6. Curved green sewing machine body (pillar, arched overarm, needle head)
    arm_mask = set()
    # Right pillar
    for y in range(4, 16):
        for x in range(19, 25):
            if not (y == 4 and x in (19, 24)):
                arm_mask.add((x, y))
    # Curved top arch
    arch_rows = {
        2: (12, 19),
        3: (9, 22),
        4: (8, 23),
        5: (7, 24),
        6: (7, 24),
        7: (7, 12),
    }
    for y, (x1, x2) in arch_rows.items():
        for x in range(x1, x2 + 1):
            arm_mask.add((x, y))
    # Inner arch curve transitions
    for x in (18, 19):
        arm_mask.add((x, 7))
    arm_mask.add((12, 8))
    arm_mask.add((18, 8))
    # Left needle head
    for y in range(7, 12):
        for x in range(7, 12):
            if not (y == 11 and x in (7, 11)):
                arm_mask.add((x, y))

    for x, y in arm_mask:
        if not is_interior(arm_mask, x, y):
            put(img, x, y, C("green", 0))
        else:
            # Top plane of curved arm & pillar
            if y == 3:
                col = C("green", 5 if x < 17 else 4)
            elif y == 4:
                col = C("green", 5 if 9 <= x <= 14 else 4)
            elif y == 5 and x < 18:
                col = C("green", 3)
            elif x <= 9:
                col = C("green", 4 if y < 9 else 3)
            elif x >= 22:
                col = C("green", 1)
            elif y >= 12 and x >= 20:
                col = C("green", 2 if x == 20 else 1)
            else:
                col = C("green", 3 if (x + y) < 28 else 2)
            put(img, x, y, col)

    # Gold filigree trim dots on green enamel
    put(img, 15, 4, C("yellow", 4))
    put(img, 16, 4, C("yellow", 3))
    put(img, 21, 8, C("yellow", 4))
    put(img, 21, 11, C("yellow", 3))

    # Small thread spool sitting on top of the right pillar
    put(img, 20, 1, C("wood", 2))
    put(img, 21, 1, C("wood", 4))
    put(img, 20, 2, C("pink", 4))
    put(img, 21, 2, C("pink", 3))

    # Steel needle bar, tension dial & needle piercing down onto the pink petal
    put(img, 9, 2, C("steel", 5))
    put(img, 7, 8, C("steel", 5))
    put(img, 8, 8, C("steel", 3))
    put(img, 9, 12, C("steel", 5))
    put(img, 10, 12, C("steel", 1))
    put(img, 9, 13, C("steel", 6))
    put(img, 10, 13, C("steel", 2))
    put(img, 9, 14, C("steel", 4))
    put(img, 8, 14, C("steel", 5))  # presser foot toe
    put(img, 9, 15, C("steel", 1))  # needle tip meeting petal

    # 7. Large ivory 4-hole button flywheel mounted on the right end (x:23..30, y:5..13)
    hline(img, 25, 28, 5, C("cream", 0))
    hline(img, 25, 28, 13, C("cream", 0))
    put(img, 24, 6, C("cream", 0))
    put(img, 29, 6, C("cream", 0))
    put(img, 24, 12, C("cream", 0))
    put(img, 29, 12, C("cream", 0))
    vline(img, 23, 7, 11, C("cream", 0))
    vline(img, 30, 7, 11, C("cream", 0))

    # 3D side edge thickness of ivory button (x=29)
    vline(img, 29, 7, 9, C("cream", 2))
    vline(img, 29, 10, 11, C("cream", 1))

    # Raised ivory outer rim (x:24..28, y:6..12)
    hline(img, 25, 27, 6, C("cream", 6))
    put(img, 28, 6, C("cream", 4))
    vline(img, 24, 7, 9, C("cream", 6))
    vline(img, 24, 10, 11, C("cream", 5))
    vline(img, 28, 7, 9, C("cream", 3))
    vline(img, 28, 10, 11, C("cream", 2))
    hline(img, 25, 27, 12, C("cream", 3))
    put(img, 28, 12, C("cream", 2))

    # Recessed inner button dish (x:25..27, y:7..11)
    for by in range(7, 12):
        for bx in range(25, 28):
            put(img, bx, by, C("cream", 5 if (bx + by) <= 34 else 4))

    # Four distinct dark buttonholes & center ivory thread cross
    for hx, hy in ((25, 8), (27, 8), (25, 10), (27, 10)):
        put(img, hx, hy, C("wood", 0))
    put(img, 26, 9, C("cream", 6))

    return img


def build_leaf_envelope_satchel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under standing satchel
    hline(img, 5, 27, 30, C("ink", 0))
    hline(img, 4, 28, 29, C("ink", 0))
    put(img, 4, 29, C("ink", 1))
    put(img, 28, 29, C("ink", 1))
    put(img, 5, 30, C("ink", 1))
    put(img, 27, 30, C("ink", 1))

    # 2. Looped vine/leaf-stem handle arching above open mouth (leaving clear hole y:4..7)
    # Top arch
    hline(img, 12, 19, 1, C("foliage", 0))
    put(img, 11, 2, C("foliage", 0))
    hline(img, 12, 16, 2, C("foliage", 5))
    hline(img, 17, 19, 2, C("moss", 3))
    put(img, 20, 2, C("foliage", 0))

    put(img, 10, 3, C("foliage", 0))
    put(img, 11, 3, C("foliage", 5))
    put(img, 12, 3, C("foliage", 3))
    hline(img, 13, 18, 3, C("foliage", 0))  # inner arch bottom outline
    put(img, 19, 3, C("foliage", 3))
    put(img, 20, 3, C("moss", 2))
    put(img, 21, 3, C("foliage", 0))

    # Left & right handle posts descending to back rim (x:12..19 remains transparent!)
    for y in range(4, 9):
        put(img, 9, y, C("foliage", 0))
        put(img, 10, y, C("foliage", 4 if y < 7 else 3))
        put(img, 11, y, C("foliage", 0))

        put(img, 20, y, C("foliage", 0))
        put(img, 21, y, C("foliage", 3 if y < 6 else 2))
        put(img, 22, y, C("foliage", 0))

    # 3. Open top cavity & back leaf-rim of satchel (3/4 top-down mouth)
    hline(img, 6, 25, 8, C("foliage", 0))
    hline(img, 6, 25, 9, C("green", 3))
    put(img, 5, 9, C("foliage", 0))
    put(img, 26, 9, C("foliage", 0))
    # Dark interior pocket cavity
    for y in range(10, 16):
        x_left = 4 if y >= 12 else 5
        x_right = 27 if y >= 11 else 26
        for x in range(x_left, x_right + 1):
            if x in (x_left, x_right):
                put(img, x, y, C("green", 0))
            elif x == x_left + 1:
                put(img, x, y, C("green", 3))
            elif x >= 25:
                put(img, x, y, C("green", 2))
            else:
                put(img, x, y, C("foliage", 0) if y < 12 else C("ink", 0))

    # 4. Broad woven green-leaf satchel body (front face x:3..24 + right side gusset x:24..28)
    body_spans = {
        11: (25, 28),
        12: (25, 28),
        13: (25, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (3, 28),
        27: (4, 27),
        28: (5, 26),
    }
    body_mask = set()
    for y, (x1, x2) in body_spans.items():
        for x in range(x1, x2 + 1):
            body_mask.add((x, y))

    for x, y in body_mask:
        if x in (3, 28) or y == 28 or (y == 27 and x in (4, 27)) or (x == 25 and y == 11):
            put(img, x, y, C("green", 0))
        elif x == 24 and 14 <= y <= 27:
            # Piped vertical seam separating front woven face from 3/4 right gusset
            put(img, x, y, C("green", 1) if y % 2 == 0 else C("foliage", 0))
        elif x > 24:
            # Shaded 3/4 right side gusset with diagonal leaf-weave
            cell = ((x - 25) + (y // 2)) % 2
            if cell == 0:
                col = C("green", 2 if y < 20 else 1)
            else:
                col = C("foliage", 2 if y < 21 else 1)
            put(img, x, y, col)
        else:
            # Front face interlocking green-leaf basketweave (3x2 tiles)
            bx = (x - 4) // 3
            by = (y - 14) // 2
            lx = (x - 4) % 3
            ly = (y - 14) % 2
            lit_bias = 1 if (x < 12 and y < 24) else 0
            if (bx + by) % 2 == 0:
                # Horizontal woven leaf strip
                if lx == 2:
                    col = C("green", 1)
                elif ly == 0:
                    col = C("green", 3 + lit_bias)
                else:
                    col = C("green", 2 + lit_bias)
            else:
                # Vertical woven leaf strip
                if ly == 1 and lx == 2:
                    col = C("foliage", 1)
                elif lx == 0:
                    col = C("foliage", 4 + lit_bias)
                else:
                    col = C("foliage", 3 + lit_bias - (1 if y > 25 else 0))
            put(img, x, y, col)

    # 5. Three pointed leaf envelopes protruding from open mouth over the front flap
    def draw_leaf_envelope(cx, apex_y, bottom_y, ramp, hi_idx, mid_idx, sh_idx, seam_idx):
        for y in range(apex_y, bottom_y + 1):
            half_w = min(3, y - apex_y)
            x1, x2 = cx - half_w, cx + half_w
            for x in range(x1, x2 + 1):
                if x == x1 or x == x2 or y == apex_y:
                    put(img, x, y, C(ramp, 0))
                else:
                    # Pointed upper flap vs lower pocket separated by diagonal V-seam
                    v_seam_y = apex_y + 4 + (2 - abs(x - cx))
                    if y == v_seam_y:
                        put(img, x, y, C(ramp, seam_idx))
                    elif y < v_seam_y:
                        put(img, x, y, C(ramp, hi_idx if x <= cx else mid_idx))
                    else:
                        put(img, x, y, C(ramp, mid_idx if x < cx else sh_idx))
        # Tiny red berry/wax envelope seal at V-vertex
        put(img, cx, apex_y + 6, C("red", 3))

    # Left (pale sage leaf), Right (fresh sprout leaf), Center (olive tea leaf, taller)
    draw_leaf_envelope(8, 7, 15, "midori", 7, 6, 5, 3)
    draw_leaf_envelope(20, 7, 15, "foliage", 6, 5, 4, 2)
    draw_leaf_envelope(14, 6, 15, "moss", 5, 4, 3, 1)

    # 6. Folded yellow front flap draping forward across the front of the satchel
    flap_spans = {
        15: (5, 23),
        16: (5, 23),
        17: (5, 23),
        18: (5, 23),
        19: (6, 22),
        20: (7, 21),
        21: (8, 20),
        22: (10, 18),
        23: (12, 16),
        24: (13, 15),
    }
    flap_mask = set()
    for y, (x1, x2) in flap_spans.items():
        for x in range(x1, x2 + 1):
            # Slight 1px dip across middle of top fold so envelopes jut cleanly over the crease
            if y == 15 and 8 <= x <= 20:
                continue
            flap_mask.add((x, y))

    # Cast shadow from yellow front flap onto the woven green satchel front
    for x, y in flap_mask:
        if (x, y + 1) not in flap_mask and (x, y + 1) in body_mask:
            put(img, x, y + 1, C("green", 0))
            if (x, y + 2) in body_mask and x < 24 and y + 2 < 28:
                put(img, x, y + 2, C("green", 1))

    for x, y in sorted(flap_mask, key=lambda p: (p[1], p[0])):
        is_top_fold = (x, y - 1) not in flap_mask
        is_edge = (
            (x - 1, y) not in flap_mask
            or (x + 1, y) not in flap_mask
            or (x, y + 1) not in flap_mask
        )
        if is_top_fold or is_edge:
            put(img, x, y, C("yellow", 0))
        else:
            # Bright 3D rolled top fold catching top-left light
            if (x, y - 2) not in flap_mask:
                col = C("yellow", 5 if x < 17 else 4)
            else:
                if x < 11 and y < 20:
                    col = C("yellow", 4)
                elif x > 18 or y >= 22:
                    col = C("yellow", 2)
                else:
                    col = C("yellow", 3)
                # Subtle central & diagonal autumn-leaf veins on yellow flap
                if x == 14 and 18 <= y <= 20:
                    col = C("yellow", 2)
                elif (x, y) in {(11, 19), (12, 20), (17, 19), (16, 20)}:
                    col = C("yellow", 2)
            put(img, x, y, col)

    # Small wooden toggle button clasp near tip of yellow front flap
    put(img, 13, 21, C("wood", 4))
    put(img, 14, 21, C("wood", 5))
    put(img, 15, 21, C("wood", 2))
    put(img, 14, 22, C("wood", 1))

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-maple-leaf-kite": build_maple_leaf_kite(),
        "fa-button-treadle-machine": build_button_treadle_machine(),
        "fa-leaf-envelope-satchel": build_leaf_envelope_satchel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()