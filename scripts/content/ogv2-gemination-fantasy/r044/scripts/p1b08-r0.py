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


def build_palette():
    pal = {}
    allowed_rgb = set()
    for name, hex_list in RAW_PALETTE.items():
        ramp = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            allowed_rgb.add(rgb)
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        pal[name] = ramp
    return pal, allowed_rgb


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def dist_to_segment(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return math.hypot(px - x0, py - y0), 0.0
    t = ((px - x0) * dx + (py - y0) * dy) / len_sq
    t = max(0.0, min(1.0, t))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_sextant_case(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    aka = pal["aka"]
    blue = pal["blue"]
    navy = pal["navy"]
    yel = pal["yellow"]
    steel = pal["steel"]
    glass = pal["glass"]
    cwhite = pal["coolwhite"]
    ink = pal["ink"]

    # 1. Open fan-shaped lid rising behind the hinge (y = 1..11)
    lid_spans = {
        1: (13, 18),
        2: (9, 22),
        3: (6, 25),
        4: (4, 27),
        5: (4, 27),
        6: (5, 26),
        7: (6, 25),
        8: (7, 24),
        9: (8, 23),
        10: (9, 22),
        11: (10, 21),
    }

    for y, (xl, xr) in lid_spans.items():
        draw.line([(xl, y), (xr, y)], fill=aka[0])

    for y in range(2, 11):
        xl, xr = lid_spans[y]
        for x in range(xl + 1, xr):
            prev_xl, prev_xr = lid_spans.get(y - 1, (32, -1))
            is_top_bevel = not (prev_xl < x < prev_xr)
            if is_top_bevel:
                c = aka[6] if x <= 14 else (aka[5] if x <= 19 else aka[4])
                put_px(img, x, y, c)
            elif x == xl + 1:
                put_px(img, x, y, aka[5] if y <= 6 else aka[4])
            elif x == xr - 1:
                put_px(img, x, y, aka[2])
            elif y == 10:
                put_px(img, x, y, aka[2] if x > 15 else aka[3])
            else:
                # Recessed blue felt lid panel
                prev2_xl, prev2_xr = lid_spans.get(y - 2, (32, -1))
                in_top_shadow = not (prev2_xl + 1 < x < prev2_xr - 1)
                if in_top_shadow or x == xl + 2:
                    put_px(img, x, y, navy[0] if x <= 14 else blue[0])
                else:
                    c = blue[1] if (x + y) % 5 != 0 else blue[2]
                    if y >= 7 and x >= 14:
                        c = blue[2]
                    put_px(img, x, y, c)

    # Small gold catch plate on top inner rim of lid
    put_px(img, 15, 2, yel[5])
    put_px(img, 16, 2, yel[3])
    put_px(img, 15, 3, yel[3])
    put_px(img, 16, 3, yel[1])

    # 2. Lower fan-shaped case: curved lower edge + 3/4 front face
    y_rim_half = {
        2: 19,
        3: 20,
        4: 21,
        5: 22,
        6: 22,
        7: 23,
        8: 23,
        9: 23,
        10: 24,
        11: 24,
        12: 24,
        13: 25,
        14: 25,
        15: 25,
    }
    y_rim = {}
    for x in range(2, 16):
        y_rim[x] = y_rim_half[x]
        y_rim[31 - x] = y_rim_half[x]

    y_top_edge = {}
    for x in range(2, 30):
        if 10 <= x <= 21:
            y_top_edge[x] = 11
        elif x < 10:
            y_top_edge[x] = 11 + (10 - x)
        else:
            y_top_edge[x] = 11 + (x - 21)

    # Soft contact shadow beneath the curved front base
    for x in range(3, 29):
        yb = y_rim[x] + 4
        sc = ink[0] if 6 <= x <= 25 else ink[1]
        put_px(img, x, yb + 1, sc)

    # Front vertical mahogany wall (depth = 4px below y_rim)
    for x in range(2, 30):
        yr = y_rim[x]
        yb = yr + 4
        for y in range(yr + 1, yb + 1):
            if x in (2, 29) or y == yb:
                put_px(img, x, y, aka[0])
            else:
                if x <= 7:
                    c = aka[5] if y == yr + 1 else aka[4]
                elif x <= 13:
                    c = aka[4] if y == yr + 1 else aka[3]
                elif x <= 19:
                    c = aka[3] if y == yr + 1 else aka[2]
                elif x <= 24:
                    c = aka[2] if y <= yr + 2 else aka[1]
                else:
                    c = aka[1]
                # Subtle horizontal mahogany grain streak
                if y == yr + 2 and (x % 6 in (1, 2)) and 5 <= x <= 21:
                    c = aka[2] if x > 12 else aka[3]
                put_px(img, x, y, c)

    # Top plane of lower case: mahogany rim + recessed blue felt cavity
    felt_pixels = set()
    for x in range(2, 30):
        yt = y_top_edge[x]
        yr = y_rim[x]
        for y in range(yt, yr + 1):
            # Outer boundary outline
            if x in (2, 29) or (x < 10 and y == yt) or (x > 21 and y == yt):
                put_px(img, x, y, aka[0])
                continue
            if y == 11:
                put_px(img, x, y, aka[1])
                continue

            # Mahogany side and curved front rim thickness
            left_wall_x = max(2, 10 - (y - 11))
            right_wall_x = min(29, 21 + (y - 11))
            in_felt = (
                y >= 13
                and (left_wall_x + 2 < x < right_wall_x - 2)
                and (y <= yr - 2)
            )

            if not in_felt:
                if y == yr:
                    c = aka[6] if x <= 11 else (aka[5] if x <= 19 else aka[4])
                elif y == yr - 1 and (left_wall_x + 2 <= x <= right_wall_x - 2):
                    c = aka[1] if x <= 18 else aka[2]
                elif x <= left_wall_x + 2:
                    c = aka[5] if x == left_wall_x + 1 else aka[2]
                elif x >= right_wall_x - 2:
                    c = aka[3] if x == right_wall_x - 1 else aka[4]
                else:
                    c = aka[4] if x <= 15 else aka[3]
                put_px(img, x, y, c)
            else:
                felt_pixels.add((x, y))
                if y == 13 or x == left_wall_x + 3:
                    c = navy[0] if y == 13 and x <= 16 else blue[0]
                elif y == 14 or x == left_wall_x + 4:
                    c = blue[1]
                elif y >= yr - 3 and x >= 13:
                    c = blue[3] if (x + y) % 3 != 0 else blue[4]
                else:
                    c = blue[2] if (x * 3 + y) % 4 != 0 else blue[3]
                put_px(img, x, y, c)

    # Two small brass hinges along the back rim (y = 11..12)
    for hx in (11, 19):
        put_px(img, hx, 11, yel[4])
        put_px(img, hx + 1, 11, yel[2])
        put_px(img, hx, 12, yel[3])
        put_px(img, hx + 1, 12, yel[0])

    # 3. Broad brass sextant nestled inside the blue felt
    sextant_px = {}

    def add_sex(x, y, c):
        if (x, y) in felt_pixels or 12 <= y <= 23:
            sextant_px[(x, y)] = c

    # Broad curved graduated arc (limb) spanning x = 7..24
    arc_y = {
        7: 19, 8: 20, 9: 20, 10: 21, 11: 21, 12: 21,
        13: 22, 14: 22, 15: 22, 16: 22, 17: 22, 18: 22,
        19: 21, 20: 21, 21: 21, 22: 20, 23: 20, 24: 19,
    }
    add_sex(6, 19, yel[0])
    add_sex(25, 19, yel[0])
    for x, ay in arc_y.items():
        # Upper graduated scale edge
        scale_c = yel[5] if x % 2 == 0 and x <= 19 else (yel[4] if x <= 21 else yel[3])
        add_sex(x, ay - 1, scale_c)
        # Lower arc rim
        low_c = yel[2] if x <= 14 else (yel[1] if x <= 21 else yel[0])
        add_sex(x, ay, low_c)

    # Radial frame struts & lattice spokes (leaving blue felt visible inside frame cutouts)
    left_arm = [(14, 14), (13, 15), (12, 16), (11, 17), (10, 18), (9, 19), (8, 19)]
    for ax, ay in left_arm:
        add_sex(ax, ay, yel[4])
        add_sex(ax + 1, ay, yel[2])

    right_arm = [(17, 14), (18, 15), (19, 16), (20, 17), (21, 18), (22, 19), (23, 19)]
    for ax, ay in right_arm:
        add_sex(ax - 1, ay, yel[3])
        add_sex(ax, ay, yel[1])

    # Central horizontal crossbar & inner lattice rings
    for x in range(11, 21):
        add_sex(x, 17, yel[3] if x <= 16 else yel[2])
    add_sex(13, 18, yel[2])
    add_sex(13, 19, yel[2])
    add_sex(18, 18, yel[2])
    add_sex(18, 19, yel[1])

    # Telescope across upper-right frame & dark sun shades on left
    add_sex(18, 15, glass[5])
    add_sex(19, 15, yel[4])
    add_sex(20, 15, yel[3])
    add_sex(21, 15, steel[2])
    add_sex(22, 15, steel[1])
    add_sex(22, 16, steel[0])
    add_sex(10, 15, glass[1])
    add_sex(11, 15, glass[2])

    # Index arm & vernier drum pivoting from apex down across the graduated arc
    for ay, ax in [(15, 16), (16, 16), (17, 16), (18, 17), (19, 17), (20, 17), (21, 17)]:
        add_sex(ax, ay, yel[4])
    add_sex(17, 22, yel[5])
    add_sex(18, 22, yel[4])
    add_sex(17, 23, yel[2])
    add_sex(18, 23, yel[0])

    # Apex pivot & silvered index mirror
    add_sex(15, 13, yel[0])
    add_sex(16, 13, yel[0])
    add_sex(15, 14, cwhite[5])
    add_sex(16, 14, yel[4])
    add_sex(15, 15, yel[3])

    # Recessed plush shadow on blue felt around sextant
    for (sx, sy) in sextant_px:
        for dx, dy in [(1, 1), (0, 1), (1, 0)]:
            nx, ny = sx + dx, sy + dy
            if (nx, ny) in felt_pixels and (nx, ny) not in sextant_px:
                put_px(img, nx, ny, navy[0] if dx == 1 and dy == 1 else blue[0])

    for (sx, sy), col in sextant_px.items():
        put_px(img, sx, sy, col)

    # 4. Gold clasp centered on the curved front face (x = 13..18, y = 25..28)
    for y in range(25, 29):
        put_px(img, 13, y, yel[0])
        put_px(img, 18, y, yel[0])
    for x in range(14, 18):
        put_px(img, x, 28, yel[0])
    put_px(img, 14, 25, yel[5])
    put_px(img, 15, 25, yel[5])
    put_px(img, 16, 25, yel[4])
    put_px(img, 17, 25, yel[3])

    put_px(img, 14, 26, yel[4])
    put_px(img, 15, 26, yel[3])
    put_px(img, 16, 26, yel[3])
    put_px(img, 17, 26, yel[2])

    put_px(img, 14, 27, yel[3])
    put_px(img, 15, 27, yel[0])
    put_px(img, 16, 27, yel[1])
    put_px(img, 17, 27, yel[2])

    return img


def draw_parrot_play_stand(pal):
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    teak = pal["floorwood"]
    drift = pal["stone"]
    coco = pal["darkwood"]
    wood = pal["wood"]
    cream = pal["cream"]
    white = pal["white"]
    red = pal["red"]
    ink = pal["ink"]

    # 1. Broad teak foot in 3/4 top-down view (top tray y = 34..42, front face down to y = 45)
    top_spans = {
        34: (6, 25),
        35: (4, 27),
        36: (3, 28),
        37: (2, 29),
        38: (2, 29),
        39: (2, 29),
        40: (3, 28),
        41: (4, 27),
        42: (6, 25),
    }

    max_top_y = {}
    min_top_y = {}
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            max_top_y[x] = max(max_top_y.get(x, y), y)
            min_top_y[x] = min(min_top_y.get(x, y), y)

    # Soft contact shadow beneath the broad teak foot
    for x, my in max_top_y.items():
        yb = my + 3
        if 4 <= x <= 27:
            sc = ink[0] if 7 <= x <= 24 else ink[1]
            put_px(img, x, yb + 1, sc)

    # Front vertical teak edge (3px thickness below front rim)
    for x, my in max_top_y.items():
        yb = my + 3
        for y in range(my + 1, yb + 1):
            if x in (2, 29) or y == yb:
                put_px(img, x, y, teak[0])
            else:
                if x <= 9:
                    c = teak[4] if y == my + 1 else teak[3]
                elif x <= 18:
                    c = teak[3] if y == my + 1 else teak[2]
                else:
                    c = teak[2] if x <= 22 and y == my + 1 else teak[1]
                put_px(img, x, y, c)

    # Teak top plane (bevelled tray rim + woodgrain planks + trunk cast shadow)
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            if y == min_top_y[x] or x in (2, 29):
                put_px(img, x, y, teak[0])
            elif y == max_top_y[x]:
                c = teak[5] if x <= 13 else (teak[4] if x <= 21 else teak[3])
                put_px(img, x, y, c)
            elif y == min_top_y[x] + 1 or x <= xl + 1:
                c = teak[5] if x <= 16 else teak[4]
                put_px(img, x, y, c)
            elif x >= xr - 1:
                put_px(img, x, y, teak[3])
            else:
                # Inner tray plank surface
                if y == 36:
                    c = teak[1] if x <= 18 else teak[2]
                else:
                    c = teak[3]
                    if (y == 38 and x % 5 in (1, 2)) or (y == 40 and x % 6 in (3, 4)):
                        c = teak[4] if x <= 15 else teak[2]
                # Cast shadow on teak top plane from driftwood trunk toward bottom-right
                if 15 <= x <= 23 and 37 <= y <= 40 and (x - 14) >= (y - 37):
                    c = teak[1]
                put_px(img, x, y, c)

    # 2. Forked driftwood perch rising from center of teak foot
    segments = [
        # Root flare & trunk
        (15.5, 38.5, 3.3, 15.5, 34.5, 2.6),
        (15.0, 38.0, 2.0, 11.5, 38.8, 1.3),
        (16.0, 38.0, 2.0, 19.5, 38.8, 1.3),
        (15.5, 34.5, 2.6, 15.5, 27.0, 2.7),
        # Left forked branch (positioned at x = 4..7 at ladder height y = 9..16)
        (15.0, 27.0, 2.4, 9.5, 23.0, 2.2),
        (9.5, 23.0, 2.2, 5.8, 17.5, 2.0),
        (5.8, 17.5, 2.0, 5.5, 9.5, 1.9),
        (5.5, 9.5, 1.9, 7.4, 5.0, 1.5),
        (5.6, 8.2, 1.6, 2.8, 7.0, 1.4),
        (5.8, 18.5, 1.3, 3.2, 17.2, 1.1),
        # Right forked branch (positioned at x = 25..28 at ladder height y = 8..15)
        (16.0, 27.0, 2.4, 21.5, 23.0, 2.2),
        (21.5, 23.0, 2.2, 25.8, 16.5, 2.0),
        (25.8, 16.5, 2.0, 26.2, 8.0, 1.9),
        (26.2, 8.0, 1.9, 24.0, 3.2, 1.5),
        (26.2, 6.5, 1.6, 29.0, 5.0, 1.4),
        (26.0, 15.5, 1.3, 28.8, 14.2, 1.1),
    ]

    drift_mask = {}
    for y in range(1, 41):
        for x in range(1, 31):
            best_margin = -999.0
            best_norm = (0.0, 0.0)
            for x0, y0, r0, x1, y1, r1 in segments:
                d, t = dist_to_segment(x, y, x0, y0, x1, y1)
                r = r0 + t * (r1 - r0)
                margin = r - d
                if margin > best_margin:
                    best_margin = margin
                    px_c = x0 + t * (x1 - x0)
                    py_c = y0 + t * (y1 - y0)
                    inv_r = 1.0 / max(0.5, r)
                    best_norm = ((x - px_c) * inv_r, (y - py_c) * inv_r)
            if best_margin >= 0.0:
                drift_mask[(x, y)] = best_norm

    # Back rail of the short red ladder (drawn behind branch wrap points at ends)
    def ladder_yb(x):
        if x <= 10:
            return 11
        if x <= 15:
            return 10
        if x <= 20:
            return 9
        return 8

    # Render driftwood with self-outline (drift[0]) and weathered sun-bleached bark grain
    for (x, y), (nx, ny) in drift_mask.items():
        is_outline = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + dx, y + dy) not in drift_mask:
                is_outline = True
                break
        if is_outline:
            put_px(img, x, y, drift[0])
        else:
            light = -0.72 * nx - 0.55 * ny
            grain = 0.16 * math.sin(y * 0.85 + x * 0.45)
            val = light + grain
            if val > 0.42:
                c = drift[6]
            elif val > 0.16:
                c = drift[5]
            elif val > -0.12:
                c = drift[4]
            elif val > -0.38:
                c = drift[3]
            else:
                c = drift[2] if y < 36 else drift[1]
            put_px(img, x, y, c)

    # Small 3/4 wood end-grain highlights on cut/broken perch tips
    for tx, ty in [(3, 7), (7, 5), (24, 3), (29, 5)]:
        if (tx, ty) in drift_mask:
            put_px(img, tx, ty, drift[5])

    # 3. Coconut cup wedged snugly into the lower fork (x = 11..20, y = 20..27)
    coco_spans = {
        20: (13, 18),
        21: (11, 20),
        22: (11, 20),
        23: (11, 20),
        24: (11, 20),
        25: (11, 20),
        26: (12, 19),
        27: (14, 17),
    }

    # Contact shadow of coconut cup on fork crotch
    for sx, sy in [(14, 28), (15, 28), (16, 28), (17, 28), (18, 27)]:
        if (sx, sy) in drift_mask:
            put_px(img, sx, sy, drift[1])

    for y, (xl, xr) in coco_spans.items():
        for x in range(xl, xr + 1):
            if y in (20, 27) or x in (xl, xr):
                put_px(img, x, y, coco[0])
            elif y == 21:
                # Upper inner white coconut flesh rim
                c = white[6] if x <= 15 else (cream[5] if x <= 17 else cream[3])
                put_px(img, x, y, c)
            elif y == 22:
                if x == 12:
                    put_px(img, x, y, white[6])
                elif x == 19:
                    put_px(img, x, y, cream[3])
                else:
                    # Deep hollow cup interior
                    put_px(img, x, y, coco[1] if x <= 15 else (coco[2] if x <= 17 else wood[2]))
            elif y == 23:
                # Front 3/4 elliptical white coconut rim lip
                if x == 12:
                    put_px(img, x, y, coco[3])
                elif x == 19:
                    put_px(img, x, y, coco[1])
                else:
                    c = white[6] if x <= 15 else (cream[5] if x <= 17 else cream[4])
                    put_px(img, x, y, c)
            else:
                # Rough fibrous dark brown coconut shell exterior
                if x <= 13:
                    c = wood[4] if y == 24 else coco[4]
                elif x <= 15:
                    c = coco[5] if (x + y) % 2 == 0 and y == 24 else coco[4]
                elif x <= 17:
                    c = coco[3] if y <= 25 else coco[2]
                else:
                    c = coco[1]
                put_px(img, x, y, c)

    # 4. Short red ladder joining the two branches in 3/4 perspective (x = 5..27)
    rung_centers = (11, 16, 21)

    # Back rail spanning behind/between the branches (x = 7..25)
    for x in range(7, 26):
        yb = ladder_yb(x)
        if (x, yb) not in drift_mask:
            put_px(img, x, yb - 1, red[0])
            put_px(img, x, yb, red[4] if x <= 17 else red[3])
            put_px(img, x, yb + 1, red[2] if x in rung_centers else red[0])

    # Three distinct self-outlined rungs across the 3px open window between rails
    for rc in rung_centers:
        yb = ladder_yb(rc)
        yf = yb + 5
        for y in range(yb + 2, yf - 1):
            put_px(img, rc - 1, y, red[0])
            put_px(img, rc, y, red[5] if y == yb + 2 else red[4])
            put_px(img, rc + 1, y, red[0])

    # Front rail wrapping onto and across both driftwood branches (x = 5..27)
    for x in range(5, 28):
        yb = ladder_yb(x)
        yf = yb + 5
        if x in (5, 27):
            for y in range(yf - 1, yf + 3):
                put_px(img, x, y, red[0])
            continue
        top_in = red[2] if x in rung_centers else red[0]
        put_px(img, x, yf - 1, top_in)
        put_px(img, x, yf, red[5] if x <= 15 else red[4])
        put_px(img, x, yf + 1, red[3] if x <= 18 else red[2])
        put_px(img, x, yf + 2, red[0])

    # Cast shadow of front rail where it clasps the left & right driftwood branches
    for sx in (6, 7, 25, 26):
        sy = ladder_yb(sx) + 8
        if (sx, sy) in drift_mask:
            put_px(img, sx, sy, drift[1])

    return img


def draw_buried_ships_bell(pal):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cream = pal["cream"]
    straw = pal["straw"]
    yel = pal["yellow"]
    teak = pal["floorwood"]
    wood = pal["wood"]
    red = pal["red"]
    ink = pal["ink"]

    # 1. Pale sand mound filling the 3/4 ground plane (x = 1..30, y = 12..29)
    sand_mask = set()
    for y in range(11, 30):
        for x in range(1, 31):
            d1 = ((x - 15.5) / 14.6) ** 2 + ((y - 22.4) / 7.3) ** 2
            d2 = ((x - 21.8) / 8.4) ** 2 + ((y - 18.2) / 6.5) ** 2
            d3 = ((x - 8.8) / 8.2) ** 2 + ((y - 23.2) / 6.0) ** 2
            if min(d1, d2, d3) <= 1.0:
                sand_mask.add((x, y))

    # Soft contact shadow beneath the bottom edge of the sand mound
    for x in range(4, 28):
        col_ys = [y for (sx, y) in sand_mask if sx == x]
        if col_ys:
            yb = max(col_ys)
            if yb < 31:
                put_px(img, x, yb + 1, ink[1] if 8 <= x <= 23 else cream[0])

    for (x, y) in sand_mask:
        is_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + dx, y + dy) not in sand_mask:
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, cream[0])
        else:
            below_out = (x, y + 1) not in sand_mask or (x, y + 2) not in sand_mask
            if below_out:
                c = cream[2] if x > 18 else cream[3]
            else:
                ripple = math.sin(x * 0.45 + y * 0.85)
                if x + y < 34 and ripple > 0.35:
                    c = cream[6]
                elif x <= 17 and y <= 24:
                    c = cream[5]
                elif ripple < -0.45 and y >= 23:
                    c = cream[3]
                else:
                    c = cream[4] if x > 19 or y > 25 else cream[5]
            put_px(img, x, y, c)

    # Excavated hollow & cast shadow of the tilted bell on the pale sand
    for y in range(15, 26):
        for x in range(4, 26):
            if (x, y) in sand_mask:
                sd = ((x - 13.5) / 9.2) ** 2 + ((y - 20.5) / 4.2) ** 2
                if sd <= 1.0:
                    is_edge = any(
                        (x + dx, y + dy) not in sand_mask
                        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    )
                    if not is_edge:
                        put_px(img, x, y, cream[1] if sd < 0.65 else cream[2])

    # 2. Tilted bronze ship's bell (crown at top-right, flared mouth facing forward)
    p0x, p0y = 18.2, 5.4
    p1x, p1y = 14.5, 17.5
    adx, ady = p1x - p0x, p1y - p0y
    axis_len = math.hypot(adx, ady)
    ax, ay = adx / axis_len, ady / axis_len
    vx, vy = ay, -ax  # (+0.957, +0.291): tilted ~17 degrees right into the sand

    def bell_radius(s):
        if s < 0.22:
            u = 1.0 - s / 0.22
            base = 4.75 * (1.0 - u * u)
        else:
            base = 4.75 + 1.25 * ((s - 0.22) / 0.78)
        flare = 3.45 * (max(0.0, (s - 0.54) / 0.46) ** 2.0)
        return base + flare

    # Bronze crown / mounting shackle at the top-back of the dome (y = 2..6, x = 16..22)
    crown_pts = {}
    for y in range(2, 7):
        for x in range(15, 23):
            u = (x - p0x) * vx + (y - p0y) * vy
            w = (x - p0x) * ax + (y - p0y) * ay
            if -3.3 <= w <= 0.6 and abs(u) <= 2.4 - 0.22 * abs(w + 1.2):
                crown_pts[(x, y)] = (u, w)

    for (x, y), (u, w) in crown_pts.items():
        is_out = any(
            (x + dx, y + dy) not in crown_pts
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_out:
            put_px(img, x, y, teak[0])
        elif abs(u) < 0.7 and -2.1 <= w <= -1.0:
            put_px(img, x, y, teak[0])
        else:
            put_px(img, x, y, yel[5] if u < -0.5 else (yel[3] if u < 0.6 else yel[1]))

    # Bell barrel surface of revolution (3/4 top plane clearly visible above flared mouth)
    barrel_px = {}
    for i in range(95):
        s = i / 94.0
        r = bell_radius(s)
        if r < 0.4:
            continue
        cx = p0x + s * adx
        cy = p0y + s * ady
        ry = 0.52 * r
        molding = (0.26 <= s <= 0.33) or (0.58 <= s <= 0.65)
        r_eff = r + (0.35 if molding else 0.0)

        steps = 120
        for j in range(steps):
            ang = math.pi + (math.pi * j) / (steps - 1)  # upper visible half-cylinder
            ca = math.cos(ang)
            sa = math.sin(ang)
            px_f = cx + r_eff * ca * vx + ry * sa * ax
            py_f = cy + r_eff * ca * vy + ry * sa * ay
            ix, iy = int(round(px_f)), int(round(py_f))

            # Lighting from top-left across curved metallic bronze barrel
            light = -0.78 * ca - 0.48 * sa
            if molding:
                light += 0.22 if s in (0.26, 0.58) or int(s * 100) in (27, 28, 59, 60) else -0.15
            barrel_px[(ix, iy)] = max(barrel_px.get((ix, iy), -9.0), light)

    # Mouth lip and deep forward-facing cavity ellipse centered at P1
    rx_out, ry_out = 9.45, 4.95
    rx_in, ry_in = 7.25, 3.55
    mouth_outer = set()
    mouth_inner = {}

    for y in range(11, 25):
        for x in range(4, 26):
            u = (x - p1x) * vx + (y - p1y) * vy
            w = (x - p1x) * ax + (y - p1y) * ay
            d_out = (u / rx_out) ** 2 + (w / ry_out) ** 2
            if d_out <= 1.0:
                mouth_outer.add((x, y))
                d_in = (u / rx_in) ** 2 + (w / ry_in) ** 2
                if d_in <= 1.0:
                    mouth_inner[(x, y)] = (u, w, d_in)

    bell_union = set(barrel_px.keys()) | mouth_outer

    # Shade outer bronze barrel with self-outline
    for (x, y) in bell_union:
        is_out = any(
            (x + dx, y + dy) not in bell_union and (x + dx, y + dy) not in crown_pts
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_out:
            put_px(img, x, y, teak[0])
        elif (x, y) in barrel_px and (x, y) not in mouth_outer:
            lv = barrel_px[(x, y)]
            if lv > 0.72:
                c = yel[5]
            elif lv > 0.45:
                c = yel[4]
            elif lv > 0.12:
                c = yel[3]
            elif lv > -0.22:
                c = yel[2] if (x + y) % 4 != 0 else straw[3]
            elif lv > -0.52:
                c = yel[1]
            else:
                c = teak[2]
            put_px(img, x, y, c)

    # Shade forward-facing flared bronze lip & dark interior cavity
    for (x, y) in mouth_outer:
        is_out = any(
            (x + dx, y + dy) not in bell_union and (x + dx, y + dy) not in crown_pts
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_out:
            put_px(img, x, y, teak[0])
            continue

        u = (x - p1x) * vx + (y - p1y) * vy
        w = (x - p1x) * ax + (y - p1y) * ay

        if (x, y) not in mouth_inner:
            # Chunky flared bronze lip
            near_inner = any((x + dx, y + dy) in mouth_inner for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            ang_l = -0.68 * (u / rx_out) - 0.62 * (w / ry_out)
            if near_inner and w < 0.0:
                c = yel[0]
            elif ang_l > 0.52:
                c = yel[5]
            elif ang_l > 0.18:
                c = yel[4]
            elif ang_l > -0.18:
                c = yel[3]
            elif ang_l > -0.48:
                c = yel[2]
            else:
                c = yel[1]
            put_px(img, x, y, c)
        else:
            # Deep shaded interior of bell mouth
            _, _, d_in = mouth_inner[(x, y)]
            if d_in > 0.82:
                c = yel[0] if w > 0.4 else teak[0]
            elif u < 1.0 and w < 0.3:
                c = wood[0]
            elif u < 3.2 and w < 1.3:
                c = teak[0]
            elif w > 1.6 and u > 1.5:
                c = yel[1]
            else:
                c = yel[0]
            put_px(img, x, y, c)

    # 3. Bronze clapper inside the mouth cavity
    put_px(img, 15, 15, yel[1])
    put_px(img, 15, 16, yel[2])
    clapper_ball = {
        (13, 17): teak[0], (14, 17): yel[3], (15, 17): teak[0],
        (13, 18): yel[5],  (14, 18): yel[4], (15, 18): yel[2],
        (13, 19): yel[2],  (14, 19): yel[1], (15, 19): teak[0],
    }
    for (cx, cy), cc in clapper_ball.items():
        put_px(img, cx, cy, cc)

    # 4. Overlapping drift of pale sand partially burying the tilted lower-right bell flank
    buried_sand = set()
    for y in range(16, 25):
        for x in range(19, 28):
            if (x, y) in sand_mask:
                bd = ((x - 23.8) / 4.8) ** 2 + ((y - 21.2) / 3.8) ** 2
                if bd <= 1.0:
                    buried_sand.add((x, y))

    for (x, y) in buried_sand:
        is_sand_outer = any(
            (x + dx, y + dy) not in sand_mask
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        is_crest = (x - 1, y) not in buried_sand or (x, y - 1) not in buried_sand
        if is_sand_outer:
            put_px(img, x, y, cream[0])
        elif is_crest and (x, y) in bell_union:
            put_px(img, x, y, cream[2] if y > 20 else cream[6])
        else:
            put_px(img, x, y, cream[5] if y <= 20 else cream[4])

    # 5. Thick red clapper rope attached to clapper, spilling forward over the lip onto sand
    rope_segs = [
        (14.0, 19.3, 1.55, 13.3, 22.0, 1.75),
        (13.3, 22.0, 1.75, 12.7, 24.6, 1.70),
        (12.7, 24.6, 1.70, 15.2, 26.8, 1.70),
        (15.2, 26.8, 1.70, 19.2, 27.0, 1.85),
        (19.2, 27.0, 1.65, 20.6, 26.4, 1.35),
    ]

    rope_mask = {}
    for y in range(17, 30):
        for x in range(10, 23):
            best_m = -999.0
            best_n = (0.0, 0.0)
            for x0, y0, r0, x1, y1, r1 in rope_segs:
                d, t = dist_to_segment(x, y, x0, y0, x1, y1)
                r = r0 + t * (r1 - r0)
                m = r - d
                if m > best_m:
                    best_m = m
                    px_c = x0 + t * (x1 - x0)
                    py_c = y0 + t * (y1 - y0)
                    best_n = ((x - px_c) / r, (y - py_c) / r)
            if best_m >= 0.0:
                rope_mask[(x, y)] = best_n

    # Rope contact shadow on pale sand
    for (rx, ry) in rope_mask:
        sx, sy = rx + 1, ry + 1
        if (sx, sy) not in rope_mask and (sx, sy) in sand_mask and sy >= 23:
            is_sand_edge = any(
                (sx + dx, sy + dy) not in sand_mask
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
            )
            if not is_sand_edge:
                put_px(img, sx, sy, cream[2])

    # Render thick braided red rope with red[0] self-outline and strand twist shading
    for (x, y), (nx, ny) in rope_mask.items():
        is_out = any(
            (x + dx, y + dy) not in rope_mask
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_out:
            put_px(img, x, y, red[0])
        else:
            light = -0.65 * nx - 0.65 * ny
            braid = 0.22 if (x + y) % 2 == 0 else -0.14
            v = light + braid
            if (x == 13 and y in (21, 22)) or (x == 19 and y == 26):
                c = red[5]
            elif v > 0.32:
                c = red[4]
            elif v > -0.08:
                c = red[3]
            elif v > -0.38:
                c = red[2]
            else:
                c = red[1]
            put_px(img, x, y, c)

    return img


def validate_sprite(img, sprite_id, expected_size, allowed_rgb):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    pal, allowed_rgb = build_palette()

    sprites = [
        ("fa-sextant-case", (32, 32), draw_sextant_case(pal)),
        ("fa-parrot-play-stand", (32, 48), draw_parrot_play_stand(pal)),
        ("fa-buried-ships-bell", (32, 32), draw_buried_ships_bell(pal)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size, allowed_rgb)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()