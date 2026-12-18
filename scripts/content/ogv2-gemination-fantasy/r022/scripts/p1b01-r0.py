import os
import random
import sys
from PIL import Image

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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def hline(px, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, x, y, col)


def vline(px, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(px, x, y, col)


def rect(px, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(px, x, y, col)


def draw_reed_sleeping_mat():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    px = img.load()

    yel = PAL["yellow"]
    strw = PAL["straw"]
    dw = PAL["darkwood"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Opaque contact shadow under flat tongue and right spiral roll
    for dx in range(18):
        y_slope = int(round(dx * 2 / 17.0))
        x_front = 2 + dx
        y_front = 25 + y_slope
        put(px, x_front + 1, y_front + 3, pav[0])
        if dx >= 4:
            put(px, x_front + 1, y_front + 2, ink[0])
    for s in range(1, 14):
        x_shift = -int(round(s * 4 / 13.0))
        x_r = 23 + x_shift
        y_r = 14 + s
        put(px, x_r + 2, y_r + 1, pav[0])
        put(px, x_r + 3, y_r + 1, pav[0])
    hline(px, 24, 29, 15, pav[0])
    hline(px, 25, 28, 14, ink[0])

    # 2. Flat front tongue (s = 1..13 forward from under the back roll)
    for s in range(1, 14):
        x_shift = -int(round(s * 4 / 13.0))
        is_band = s in (4, 5, 9, 10)
        for dx in range(18):
            x = 6 + dx + x_shift
            y_slope = int(round(dx * 2 / 17.0))
            y = 12 + y_slope + s

            # Left outline of tongue
            if dx == 0:
                put(px, x - 1, y, dw[0] if is_band else yel[0])

            if is_band:
                # Dark woven band crossing the flat front tongue
                if dx == 0:
                    col = dw[3]
                elif dx >= 16:
                    col = dw[1]
                else:
                    weave = (dx + s) % 3
                    if weave == 0:
                        col = dw[4] if dx < 10 else dw[3]
                    elif weave == 1:
                        col = dw[2]
                    else:
                        col = dw[1]
                put(px, x, y, col)
            else:
                # Golden woven reed top surface
                if s == 1:
                    # Cast shadow tucked right under cylinder roll
                    col = yel[1] if (dx % 4 == 0 or dx > 12) else yel[2]
                elif s == 2:
                    col = yel[3] if dx < 12 else yel[2]
                else:
                    if dx % 4 == 0:
                        # Subtle vertical warp binder thread
                        col = strw[3] if dx < 11 else yel[2]
                    elif dx < 6 and s in (3, 6, 7, 11, 12):
                        col = yel[5] if (dx + s) % 3 == 0 else yel[4]
                    elif dx < 13:
                        col = yel[4] if (s % 2 == 0) else yel[3]
                    else:
                        col = yel[3] if (s % 2 == 0) else strw[3]
                put(px, x, y, col)

            # Front 2px thickness face of tongue at s == 13
            if s == 13:
                if dx == 0:
                    put(px, x - 1, y + 1, yel[0])
                edge_col = yel[2] if (dx % 2 == 0 and dx < 13) else yel[1]
                put(px, x, y + 1, edge_col)
                put(px, x, y + 2, yel[0])

            # Right 2px thickness face along dx == 17
            if dx == 17:
                if is_band:
                    put(px, x + 1, y, dw[1])
                    put(px, x + 1, y + 1, dw[1])
                    put(px, x + 2, y, dw[0])
                    put(px, x + 2, y + 1, dw[0])
                else:
                    put(px, x + 1, y, yel[1])
                    put(px, x + 2, y, yel[0])
                if s == 13:
                    put(px, x + 1, y + 1, yel[1])
                    put(px, x + 1, y + 2, yel[0])
                    put(px, x + 2, y + 1, yel[0])

    # 3. Thick rolled cylinder body at the back (x = 5..23)
    # Left rounded end-cap of cylinder at x = 5..6
    vline(px, 5, 5, 10, yel[0])
    put(px, 6, 4, yel[0])
    put(px, 6, 11, yel[0])

    for x in range(6, 24):
        if x <= 11:
            y_top = 3
        elif x <= 18:
            y_top = 4
        else:
            y_top = 5

        for dy in range(10):
            y = y_top + dy
            if x == 6 and dy in (0, 9):
                continue
            if dy == 0 or dy == 9:
                col = yel[0]
            elif dy == 1:
                col = yel[5] if (x < 15 and x % 4 != 0) else yel[4]
            elif dy == 2:
                if x % 4 == 0:
                    col = strw[4]
                else:
                    col = yel[5] if x < 17 else yel[4]
            elif dy == 3:
                col = yel[3] if x % 4 == 0 else yel[4]
            elif dy == 4:
                col = strw[3] if x % 4 == 0 else (yel[4] if x < 12 else yel[3])
            elif dy == 5:
                col = yel[2] if x % 4 == 0 else yel[3]
            elif dy == 6:
                col = yel[2] if x < 16 else strw[2]
            elif dy == 7:
                col = yel[1] if x % 4 == 0 else yel[2]
            else:  # dy == 8
                col = yel[1]
            put(px, x, y, col)

    # 4. Thick spiral end face at back-right (x = 22..30, y = 5..14)
    # Single continuous golden reed sheet unrolling off the underside into the tongue
    spiral_rows = [
        "..00000..",  # y=5
        ".0455430.",  # y=6
        "s41000130",  # y=7
        "s40453020",  # y=8
        "s40403020",  # y=9
        "s30403020",  # y=10
        "s30300020",  # y=11
        "030332220",  # y=12
        ".3022210.",  # y=13
        "..00000..",  # y=14
    ]
    spiral_map = {
        "0": yel[0],
        "s": yel[1],
        "1": yel[1],
        "2": yel[2],
        "3": yel[3],
        "4": yel[4],
        "5": yel[5],
    }
    for ry, row in enumerate(spiral_rows):
        y = 5 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 22 + rx, y, spiral_map[ch])

    return img


def draw_camp_water_bag():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    px = img.load()

    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    strw = PAL["straw"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Opaque contact shadow under flattened base
    hline(px, 6, 26, 28, pav[0])
    hline(px, 5, 27, 29, pav[0])
    hline(px, 8, 24, 30, pav[0])
    hline(px, 9, 24, 29, ink[0])

    # 2. Broad bulging hide silhouette on flattened base (y = 9..28)
    body_spans = {
        9: (11, 20),
        10: (9, 22),
        11: (7, 24),
        12: (6, 25),
        13: (5, 26),
        14: (5, 26),
        15: (4, 27),
        16: (4, 27),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
    }
    body_mask = set()
    for y, (x1, x2) in body_spans.items():
        for x in range(x1, x2 + 1):
            body_mask.add((x, y))

    for x, y in body_mask:
        is_edge = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y - 1) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_edge and y > 9:
            put(px, x, y, ced[0])
            continue

        # 3/4 top-down lighting: top shoulder plane (y=10..15) + bulging front (y=16..27)
        if y <= 14:
            # Visible 3/4 upper shoulder plane lit from top-left
            if x <= 12 and 11 <= y <= 13:
                col = ced[6] if (x + y) % 2 == 0 else ced[5]
            elif x <= 16:
                col = ced[5]
            elif x <= 21:
                col = ced[4]
            else:
                col = ced[3]
        elif y <= 18:
            # Upper belly transition
            if 6 <= x <= 11 and y <= 17:
                col = ced[5]
            elif x <= 16:
                col = ced[4]
            elif x <= 22:
                col = ced[3]
            elif x <= 25:
                col = ced[2]
            else:
                col = ced[1]
        elif y <= 24:
            # Broad bulging lower front
            if 5 <= x <= 9 and y <= 20:
                col = ced[4]
            elif x <= 14:
                col = ced[4] if y <= 21 else ced[3]
            elif x <= 20:
                col = ced[3] if y <= 21 else ced[2]
            elif x <= 24:
                col = ced[2]
            else:
                col = ced[1]
        else:
            # Flattened base welt (y = 25..27)
            if y == 25:
                col = ced[2] if x <= 18 else ced[1]
            else:
                col = ced[2] if x <= 12 else ced[1]
        put(px, x, y, col)

    # Subtle hide grain texture & flattened base stitch line
    for gx, gy, gc in [
        (8, 12, ced[6]),
        (9, 12, ced[6]),
        (7, 13, ced[6]),
        (9, 19, ced[3]),
        (10, 22, ced[2]),
        (21, 17, ced[2]),
        (22, 20, ced[1]),
    ]:
        put(px, gx, gy, gc)
    for sx in range(7, 25, 2):
        put(px, sx, 26, ced[1] if sx > 15 else ced[3])

    # 3. Two loop handles flanking the neck (with 2x3 transparent holes)
    # Left handle (x = 4..10, y = 4..11)
    hline(px, 6, 9, 4, ced[0])
    put(px, 5, 5, ced[0])
    hline(px, 6, 8, 5, ced[5])
    put(px, 9, 5, ced[4])
    put(px, 4, 6, ced[0])
    put(px, 5, 6, ced[6])
    put(px, 6, 6, ced[4])
    hline(px, 7, 8, 6, ced[0])
    put(px, 9, 6, ced[4])
    for hy in (7, 8, 9):
        put(px, 4, hy, ced[0])
        put(px, 5, hy, ced[5] if hy < 9 else ced[4])
        put(px, 6, hy, ced[0])
        put(px, 7, hy, TRANSPARENT)
        put(px, 8, hy, TRANSPARENT)
        put(px, 9, hy, ced[0])
        if hy >= 8:
            put(px, 10, hy, ced[0])
    put(px, 5, 10, ced[0])
    put(px, 6, 10, ced[4])
    hline(px, 7, 8, 10, ced[0])
    put(px, 6, 11, ced[0])
    put(px, 7, 11, ced[4])
    put(px, 7, 12, dw[2])

    # Right handle (x = 21..27, y = 4..11)
    hline(px, 22, 25, 4, ced[0])
    put(px, 22, 5, ced[3])
    hline(px, 23, 25, 5, ced[4])
    put(px, 26, 5, ced[0])
    put(px, 22, 6, ced[3])
    hline(px, 23, 24, 6, ced[0])
    put(px, 25, 6, ced[3])
    put(px, 26, 6, ced[4])
    put(px, 27, 6, ced[0])
    for hy in (7, 8, 9):
        if hy >= 8:
            put(px, 21, hy, ced[0])
        put(px, 22, hy, ced[0])
        put(px, 23, hy, TRANSPARENT)
        put(px, 24, hy, TRANSPARENT)
        put(px, 25, hy, ced[0])
        put(px, 26, hy, ced[3] if hy < 9 else ced[2])
        put(px, 27, hy, ced[0])
    hline(px, 23, 24, 10, ced[0])
    put(px, 25, 10, ced[2])
    put(px, 26, 10, ced[0])
    put(px, 24, 11, ced[2])
    put(px, 25, 11, ced[0])
    put(px, 24, 12, dw[1])

    # 4. Dark open neck (3/4 oval mouth at y = 3..8 + cinched collar at y = 9..10)
    hline(px, 12, 19, 3, ced[0])
    put(px, 11, 4, ced[0])
    hline(px, 12, 16, 4, ced[5])
    hline(px, 17, 19, 4, ced[3])
    put(px, 20, 4, ced[0])

    # Open dark interior y = 5..7
    put(px, 10, 5, ced[0])
    put(px, 11, 5, ced[5])
    hline(px, 12, 17, 5, dw[0])
    hline(px, 18, 19, 5, ink[0])
    put(px, 20, 5, ced[3])
    put(px, 21, 5, ced[0])

    put(px, 10, 6, ced[0])
    put(px, 11, 6, ced[6])
    hline(px, 12, 16, 6, ink[0])
    hline(px, 17, 19, 6, dw[1])
    put(px, 20, 6, ced[3])
    put(px, 21, 6, ced[0])

    put(px, 10, 7, ced[0])
    hline(px, 11, 12, 7, ced[5])
    hline(px, 13, 18, 7, ink[0])
    put(px, 19, 7, ced[3])
    put(px, 20, 7, ced[2])
    put(px, 21, 7, ced[0])

    # Front rim of open mouth (y = 8)
    put(px, 11, 8, ced[0])
    hline(px, 12, 14, 8, ced[6])
    hline(px, 15, 17, 8, ced[5])
    hline(px, 18, 19, 8, ced[3])
    put(px, 20, 8, ced[0])

    # Cinched dark cord binding around neck (y = 9..10)
    put(px, 11, 9, dw[0])
    hline(px, 12, 14, 9, dw[4])
    hline(px, 15, 17, 9, dw[3])
    hline(px, 18, 19, 9, dw[1])
    put(px, 20, 9, dw[0])

    put(px, 11, 10, dw[1])
    hline(px, 12, 15, 10, dw[2])
    hline(px, 16, 19, 10, dw[1])
    put(px, 20, 10, dw[0])

    # 5. Heavy stitched seam down the bulging center front (x = 14..17, y = 11..27)
    for y in range(11, 28):
        # Central recessed seam groove & raised left welt highlight
        put(px, 14, y, ced[5] if y <= 20 else ced[4])
        put(px, 15, y, dw[1] if y % 2 == 1 else ced[0])
        put(px, 16, y, ced[1] if y <= 22 else ced[0])
        if y % 2 == 0 and y <= 26:
            # Heavy horizontal rawhide cross-stitch with dark stitch holes
            put(px, 14, y, ced[1])
            put(px, 15, y, strw[4] if y <= 20 else strw[3])
            put(px, 16, y, strw[3] if y <= 20 else strw[2])
            put(px, 17, y, dw[1])

    return img


def draw_griddle_stones():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    px = img.load()

    kur = PAL["kuro"]
    stn = PAL["stone"]
    crm = PAL["cream"]
    red = PAL["red"]
    org = PAL["orange"]
    aka = PAL["aka"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Opaque contact shadows under stones and ember bed
    hline(px, 2, 9, 27, pav[0])
    hline(px, 3, 8, 28, pav[0])
    hline(px, 22, 29, 27, pav[0])
    hline(px, 23, 28, 28, pav[0])
    hline(px, 8, 23, 28, ink[0])
    hline(px, 10, 21, 29, pav[0])
    put(px, 9, 6, pav[0])
    put(px, 22, 6, pav[0])

    # 2. Back-center squat stone cradling back edge of griddle (x = 10..21, y = 1..6)
    back_stone = [
        "...000000...",  # y=1
        ".0056654400.",  # y=2
        "056665544320",  # y=3
        "045544333210",  # y=4
        "033322221110",  # y=5
    ]
    stn_map = {str(i): stn[i] for i in range(7)}
    for ry, row in enumerate(back_stone):
        y = 1 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 10 + rx, y, stn_map[ch])

    # 3. Strip of red embers under the front edge (x = 8..23, y = 21..27)
    ember_rows = [
        ".01121211212110.",  # y=21 (tucked right under griddle front edge)
        "0123421343123210",  # y=22
        "02454124O5214530",  # y=23
        "0134203543123O40",  # y=24
        "0122123432012320",  # y=25
        ".01011221101110.",  # y=26
        "..000000000000..",  # y=27
    ]
    emb_map = {
        "0": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
        "O": org[4],
    }
    for ry, row in enumerate(ember_rows):
        y = 21 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 8 + rx, y, emb_map[ch])

    # 4. Front-left and front-right squat stones (drawn so embers tuck between them)
    left_stone = [
        "..0000...",  # y=16
        ".056540..",  # y=17
        "05665430.",  # y=18
        "04543320.",  # y=19
        "03432210.",  # y=20
        "033211110",  # y=21
        "0443322w0",  # y=22
        "0343222w0",  # y=23
        "033222110",  # y=24
        ".0222110.",  # y=25
        "..00000..",  # y=26
    ]
    right_stone = [
        "...0000..",  # y=16
        "..045540.",  # y=17
        ".03455430",  # y=18
        ".02344320",  # y=19
        ".01233210",  # y=20
        "011112210",  # y=21
        "0w3332210",  # y=22
        "0w3322110",  # y=23
        "012221110",  # y=24
        ".0121110.",  # y=25
        "..00000..",  # y=26
    ]
    stn_map_warm = dict(stn_map)
    stn_map_warm["w"] = aka[3]
    for ry, row in enumerate(left_stone):
        y = 16 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 1 + rx, y, stn_map_warm[ch])
    for ry, row in enumerate(right_stone):
        y = 16 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 22 + rx, y, stn_map_warm[ch])

    # 5. Square black griddle resting on the three stones (x = 5..26, y = 6..20)
    # Top plane y = 6..18 (13px), front vertical iron face y = 19..20 (2px)
    for y in range(6, 21):
        for x in range(5, 27):
            # Subtle 1px forged corner bevel at extreme corners
            if (x in (5, 26)) and (y in (6, 20)):
                continue

            # Outer outline in darkest kuro[0]
            if (
                y == 6
                or y == 20
                or x == 5
                or x == 26
                or (x in (6, 25) and y in (6, 20))
            ):
                # Subtle warm ember reflection on center underside edge
                if y == 20 and 11 <= x <= 20 and x % 2 == 0:
                    put(px, x, y, red[0])
                else:
                    put(px, x, y, kur[0])
                continue

            if y == 7:
                # Raised back rim of griddle
                col = kur[4] if x <= 11 else (kur[3] if x <= 19 else kur[2])
            elif y == 18:
                # Front bevel lip separating top plane from front face
                col = kur[4] if x <= 13 else (kur[3] if x <= 21 else kur[2])
            elif y == 19:
                # Front thickness face of heavy black griddle
                if 12 <= x <= 19 and x % 3 == 0:
                    col = aka[1]
                elif x <= 14:
                    col = kur[2] if x <= 8 else kur[1]
                else:
                    col = kur[1] if x <= 21 else kur[0]
            elif x == 6:
                # Lit left raised rim
                col = kur[4] if y <= 13 else kur[3]
            elif x == 25:
                # Shaded right raised rim
                col = kur[2] if y <= 13 else kur[1]
            else:
                # Flat seasoned black iron cooking surface (x = 7..24, y = 8..17)
                d = (x - 7) + (y - 8)
                if d <= 5:
                    col = kur[3] if (x + y) % 2 == 0 else kur[2]
                elif d <= 15:
                    col = kur[2]
                else:
                    col = kur[1]
            put(px, x, y, col)

    # 6. Two pale rounds of flatbread on top of the griddle
    bread_1 = [
        "..00000..",  # y=8
        ".0566650.",  # y=9
        "056626540",  # y=10
        "053551430",  # y=11
        ".0443330.",  # y=12
        "..00000..",  # y=13
    ]
    bread_2 = [
        "..00000..",  # y=12
        ".0566550.",  # y=13
        "056256540",  # y=14
        "045514430",  # y=15
        ".0443320.",  # y=16
        "..00000..",  # y=17
    ]
    crm_map = {str(i): crm[i] for i in range(7)}

    for ry, row in enumerate(bread_1):
        y = 8 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 7 + rx, y, crm_map[ch])

    for ry, row in enumerate(bread_2):
        y = 12 + ry
        for rx, ch in enumerate(row):
            if ch != ".":
                put(px, 15 + rx, y, crm_map[ch])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-reed-sleeping-mat": draw_reed_sleeping_mat(),
        "fa-camp-water-bag": draw_camp_water_bag(),
        "fa-griddle-stones": draw_griddle_stones(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()