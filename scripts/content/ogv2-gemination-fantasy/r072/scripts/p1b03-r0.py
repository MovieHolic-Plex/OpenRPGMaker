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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_split_log_gameboard():
    """32x32 split timber slab on two bark feet, cream/brown checkerboard top, jagged front bark."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]
    darkwood = RAMPS["darkwood"]
    cream = RAMPS["cream"]
    soil = RAMPS["soil"]

    # 1. Soft opaque contact shadows under the two bark feet
    hline(img, 4, 12, 28, soil[0])
    hline(img, 6, 10, 29, soil[0])
    px(img, 4, 27, soil[0])
    px(img, 12, 27, soil[0])

    hline(img, 19, 27, 28, soil[0])
    hline(img, 21, 25, 29, soil[0])
    px(img, 19, 27, soil[0])
    px(img, 27, 27, soil[0])

    # 2. Two chunky bark feet underneath the slab
    # Left bark foot (x=5..11, y=22..27)
    vline(img, 5, 22, 26, darkwood[0])
    vline(img, 11, 22, 26, darkwood[0])
    hline(img, 6, 10, 27, darkwood[0])
    rect(img, 6, 22, 10, 23, darkwood[1])
    px(img, 6, 24, wood[3])
    px(img, 6, 25, wood[3])
    px(img, 6, 26, wood[2])
    px(img, 7, 24, wood[4])
    px(img, 7, 25, wood[3])
    px(img, 7, 26, wood[2])
    vline(img, 8, 23, 26, darkwood[1])
    px(img, 9, 24, wood[3])
    px(img, 9, 25, darkwood[3])
    px(img, 9, 26, darkwood[2])
    px(img, 10, 24, darkwood[3])
    px(img, 10, 25, darkwood[2])
    px(img, 10, 26, darkwood[1])

    # Right bark foot (x=20..26, y=22..27)
    vline(img, 20, 22, 26, darkwood[0])
    vline(img, 26, 22, 26, darkwood[0])
    hline(img, 21, 25, 27, darkwood[0])
    rect(img, 21, 22, 25, 23, darkwood[1])
    px(img, 21, 24, wood[3])
    px(img, 21, 25, wood[2])
    px(img, 21, 26, darkwood[3])
    px(img, 22, 24, wood[2])
    px(img, 22, 25, darkwood[3])
    px(img, 22, 26, darkwood[2])
    vline(img, 23, 23, 26, darkwood[1])
    px(img, 24, 24, darkwood[3])
    px(img, 24, 25, darkwood[2])
    px(img, 24, 26, darkwood[1])
    px(img, 25, 24, darkwood[2])
    px(img, 25, 25, darkwood[1])
    px(img, 25, 26, darkwood[1])

    # 3. Top flat split-timber plane (y=5..15) with slight 3/4 perspective widening
    hline(img, 3, 28, 5, cedar[0])

    # Back sapwood rim (y=6)
    px(img, 2, 6, cedar[0])
    px(img, 29, 6, cedar[0])
    for x in range(3, 29):
        if x < 11:
            c = cedar[6]
        elif x < 21:
            c = cedar[5]
        else:
            c = cedar[4]
        px(img, x, 6, c)
    px(img, 7, 6, cedar[5])
    px(img, 15, 6, cedar[4])
    px(img, 24, 6, cedar[3])

    # Side sapwood borders + outlines for y=7..14
    for y in range(7, 15):
        if y <= 8:
            px(img, 2, y, cedar[0])
            px(img, 3, y, cedar[6] if y == 7 else cedar[5])
            px(img, 28, y, cedar[4] if y == 7 else cedar[3])
            px(img, 29, y, cedar[0])
        else:
            px(img, 1, y, cedar[0])
            px(img, 2, y, cedar[6] if y < 13 else cedar[5])
            px(img, 3, y, cedar[5] if y % 2 == 0 else cedar[6])
            px(img, 28, y, cedar[4] if y % 2 == 0 else cedar[3])
            px(img, 29, y, cedar[3])
            px(img, 30, y, cedar[0])

    # Bold 8x4 cream-and-brown checkerboard across flat top (x=4..27, y=7..14; each tile 3x2 px)
    for r in range(4):
        for c in range(8):
            x0 = 4 + c * 3
            y0 = 7 + r * 2
            falloff = c + r
            if (c + r) % 2 == 0:
                if falloff <= 3:
                    rect(img, x0, y0, x0 + 2, y0 + 1, cream[6])
                    px(img, x0 + 1, y0 + 1, cream[5])
                elif falloff <= 7:
                    rect(img, x0, y0, x0 + 2, y0 + 1, cream[5])
                    px(img, x0, y0, cream[6])
                    px(img, x0 + 2, y0 + 1, cream[4])
                else:
                    rect(img, x0, y0, x0 + 2, y0 + 1, cream[4])
                    px(img, x0, y0, cream[5])
                    px(img, x0 + 2, y0 + 1, cream[3])
            else:
                if falloff <= 3:
                    rect(img, x0, y0, x0 + 2, y0 + 1, wood[4])
                    px(img, x0, y0, wood[5])
                    px(img, x0 + 2, y0 + 1, wood[3])
                elif falloff <= 7:
                    rect(img, x0, y0, x0 + 2, y0 + 1, wood[3])
                    px(img, x0, y0, wood[4])
                    px(img, x0 + 2, y0 + 1, wood[2])
                else:
                    rect(img, x0, y0, x0 + 2, y0 + 1, wood[2])
                    px(img, x0, y0, wood[3])
                    px(img, x0 + 2, y0 + 1, wood[1])

    # Front split-wood lip (y=15) catching top-left light above rough bark
    px(img, 1, 15, cedar[0])
    px(img, 30, 15, cedar[0])
    for x in range(2, 30):
        if x < 12:
            c = cedar[6]
        elif x < 22:
            c = cedar[5]
        else:
            c = cedar[4]
        px(img, x, 15, c)
    for gx in (6, 11, 16, 20, 26):
        px(img, gx, 15, cedar[4] if gx < 18 else cedar[3])

    # 4. Jagged bark front face (y=16..23) with half-round split log ends
    vline(img, 1, 16, 18, darkwood[0])
    vline(img, 30, 16, 18, darkwood[0])

    # Left & right curved half-log end flanks (x=2 and x=29)
    px(img, 2, 16, wood[4])
    px(img, 2, 17, wood[3])
    px(img, 2, 18, darkwood[3])
    px(img, 2, 19, darkwood[0])
    px(img, 2, 20, darkwood[0])

    px(img, 29, 16, darkwood[3])
    px(img, 29, 17, darkwood[2])
    px(img, 29, 18, darkwood[1])
    px(img, 29, 19, darkwood[0])
    px(img, 29, 20, darkwood[0])

    # Jagged lower bark edge heights for x=3..28 (26 columns)
    bot_y_list = [
        21, 22, 23, 22, 21, 22, 23, 23, 21, 22, 23, 21, 22,
        23, 22, 21, 23, 22, 21, 23, 23, 22, 21, 22, 23, 21,
    ]
    fissure_cols = {7, 11, 14, 18, 21, 25}
    sapwood_nicks = {4, 9, 14, 19, 24, 27}

    for idx, x in enumerate(range(3, 29)):
        by = bot_y_list[idx]
        left_fissure = (x - 1) in fissure_cols or x == 3
        is_fissure = x in fissure_cols

        for y in range(16, by):
            if y == 16 and x in sapwood_nicks:
                px(img, x, y, cedar[4] if x < 17 else cedar[3])
                continue
            if is_fissure and y >= 17:
                px(img, x, y, darkwood[1] if y < by - 1 else darkwood[0])
                continue

            if x < 16:
                if left_fissure and y <= 19:
                    c = wood[4]
                elif y == 16:
                    c = wood[3]
                elif y <= 19:
                    c = wood[3] if (x + y) % 2 == 0 else wood[2]
                else:
                    c = darkwood[3] if y < by - 1 else darkwood[2]
            else:
                if left_fissure and y <= 19:
                    c = wood[3]
                elif y == 16:
                    c = wood[2]
                elif y <= 19:
                    c = wood[2] if (x + y) % 2 == 0 else darkwood[3]
                else:
                    c = darkwood[2] if y < by - 1 else darkwood[1]
            px(img, x, y, c)

        # Jagged bottom bark outline
        px(img, x, by, darkwood[0])

    return img


def draw_saddlecloth_roll():
    """32x16 thick rust-red saddlecloth rolled from both ends, twin spiral ends, narrow cream strap."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    brick = RAMPS["brick"]
    cream = RAMPS["cream"]
    soil = RAMPS["soil"]

    # 1. Soft opaque contact shadow following the pinched double-lobe silhouette
    hline(img, 3, 12, 14, soil[0])
    hline(img, 5, 10, 15, soil[0])
    hline(img, 13, 18, 13, soil[0])
    hline(img, 19, 28, 14, soil[0])
    hline(img, 21, 26, 15, soil[0])

    # 2. Left plump rust-red wool lobe (x=3..13, y=1..13)
    top_left = {3: 3, 4: 2, 5: 1, 6: 1, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 2, 13: 3}
    bot_left = {3: 12, 4: 12, 5: 12, 6: 12, 7: 13, 8: 13, 9: 13, 10: 13, 11: 13, 12: 12, 13: 12}

    for x in range(3, 14):
        ty = top_left[x]
        by = bot_left[x]
        px(img, x, ty, brick[0])
        px(img, x, by, brick[0])
        for y in range(ty + 1, by):
            if y <= 3:
                c = brick[6] if 5 <= x <= 9 else brick[5]
            elif y <= 5:
                c = brick[5] if x <= 10 else brick[4]
            elif y <= 7:
                c = brick[4]
            elif y <= 9:
                c = brick[3]
            elif y <= 11:
                c = brick[2]
            else:
                c = brick[1]
            px(img, x, y, c)

    # Pinch compression folds on left lobe converging toward the strap
    px(img, 10, 5, brick[3])
    px(img, 11, 5, brick[3])
    px(img, 12, 6, brick[2])
    px(img, 13, 6, brick[1])
    px(img, 9, 8, brick[2])
    px(img, 10, 8, brick[2])
    px(img, 11, 8, brick[2])
    px(img, 12, 8, brick[1])
    px(img, 13, 8, brick[1])
    px(img, 10, 10, brick[1])
    px(img, 11, 10, brick[1])
    px(img, 12, 10, brick[1])
    px(img, 13, 10, brick[1])
    vline(img, 13, 4, 11, brick[1])
    px(img, 13, 4, brick[3])

    # 3. Right plump rust-red wool lobe (x=18..28, y=1..13)
    for x in range(18, 29):
        mx = 31 - x
        ty = top_left[mx]
        by = bot_left[mx]
        px(img, x, ty, brick[0])
        px(img, x, by, brick[0])
        for y in range(ty + 1, by):
            if y <= 3:
                c = brick[6] if 20 <= x <= 22 else brick[5]
            elif y <= 5:
                c = brick[4] if x >= 24 else brick[5]
            elif y <= 7:
                c = brick[3] if x >= 23 else brick[4]
            elif y <= 9:
                c = brick[2] if x >= 23 else brick[3]
            else:
                c = brick[1]
            px(img, x, y, c)

    # Pinch compression folds on right lobe radiating from the strap
    vline(img, 18, 4, 11, brick[1])
    px(img, 18, 4, brick[3])
    px(img, 19, 6, brick[2])
    px(img, 20, 5, brick[3])
    px(img, 21, 5, brick[3])
    px(img, 19, 8, brick[1])
    px(img, 20, 8, brick[2])
    px(img, 21, 8, brick[2])
    px(img, 19, 10, brick[1])
    px(img, 20, 10, brick[1])

    # 4. Twin spiral ends angled slightly forward on left (x=1..7, y=4..12) & right (x=24..30, y=4..12)
    # 7x9 spiral map: O=outer outline, R=inner cylinder rim, H=lit coil, M=mid coil, S=shaded coil, D=spiral groove
    spiral_left = [
        ".OOORR.",
        "OHHMMSR",
        "OHDDDSR",
        "OHDHHDR",
        "OMDHDMR",
        "OMDHHMR",
        "OSDDDSR",
        "OSMMMDO",
        ".OOOOO.",
    ]
    left_map = {
        "O": brick[0],
        "R": brick[3],
        "H": brick[6],
        "M": brick[4],
        "S": brick[2],
        "D": brick[0],
    }
    for dy, row in enumerate(spiral_left):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            color = left_map[ch]
            if ch == "D" and dy in (2, 3) and dx >= 3:
                color = brick[1]
            if ch == "R" and dy >= 5:
                color = brick[2]
            if ch == "H" and dy >= 5:
                color = brick[5]
            px(img, 1 + dx, 4 + dy, color)

    spiral_right = [row[::-1] for row in spiral_left]
    for dy, row in enumerate(spiral_right):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "O":
                color = brick[0]
            elif ch == "D":
                color = brick[1] if (dy in (2, 3) and dx <= 3) else brick[0]
            elif ch == "R":
                color = brick[3] if dy <= 3 else brick[2]
            elif ch == "H":
                color = brick[5] if dy <= 4 else brick[4]
            elif ch == "M":
                color = brick[4] if dy <= 4 else brick[3]
            else:
                color = brick[2] if dy <= 5 else brick[1]
            px(img, 24 + dx, 4 + dy, color)

    # 5. Narrow cream strap tightly cinching the pinched middle (x=14..17, y=3..12)
    hline(img, 14, 17, 3, cream[0])
    hline(img, 14, 17, 12, cream[0])

    # Top plane of cream strap (y=4..6)
    strap_rows = {
        4: (cream[6], cream[6], cream[5], cream[1]),
        5: (cream[6], cream[5], cream[5], cream[1]),
        6: (cream[5], cream[5], cream[4], cream[1]),
        # Keeper loop / buckle cinch on front (y=7..8)
        7: (cream[2], cream[6], cream[4], cream[0]),
        8: (cream[3], cream[2], cream[1], cream[0]),
        # Lower front face of strap (y=9..11)
        9: (cream[4], cream[4], cream[3], cream[1]),
        10: (cream[4], cream[3], cream[2], cream[1]),
        11: (cream[2], cream[2], cream[1], cream[0]),
    }
    for y, cols in strap_rows.items():
        for i, c in enumerate(cols):
            px(img, 14 + i, y, c)

    return img


def draw_stoneware_coffee_pot():
    """32x32 squat ochre coffee pot, broad triangular belly, stepped lid, blunt dark spout, open handle."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    yellow = RAMPS["yellow"]
    darkwood = RAMPS["darkwood"]
    soil = RAMPS["soil"]

    # 1. Soft opaque contact shadow under the broad stoneware base
    hline(img, 6, 23, 27, soil[0])
    hline(img, 5, 24, 28, soil[0])
    hline(img, 7, 22, 29, soil[0])
    hline(img, 10, 19, 30, soil[0])

    # 2. Squat broad triangular belly & elliptical 3/4 base (y=11..28, symmetric around x=14.5)
    belly_spans = {
        11: (9, 20),
        12: (9, 20),
        13: (8, 21),
        14: (8, 21),
        15: (7, 22),
        16: (7, 22),
        17: (6, 23),
        18: (6, 23),
        19: (5, 24),
        20: (5, 24),
        21: (4, 25),
        22: (4, 25),
        23: (4, 25),
        24: (5, 24),
        25: (6, 23),
        26: (7, 22),
        27: (9, 20),
        28: (11, 18),
    }

    for y, (xl, xr) in belly_spans.items():
        if y == 28:
            hline(img, xl, xr, y, yellow[0])
            continue
        px(img, xl, y, yellow[0])
        px(img, xr, y, yellow[0])

        inner_w = max(1, (xr - 1) - (xl + 1))
        for x in range(xl + 1, xr):
            u = (x - (xl + 1)) / inner_w
            if u < 0.11:
                idx = 3 if y <= 20 else 2
            elif u < 0.23 and 14 <= y <= 22:
                idx = 5
            elif u < 0.38:
                idx = 4
            elif u < 0.64:
                idx = 3
            elif u < 0.84:
                idx = 2
            else:
                idx = 1

            # 3/4 wheel-thrown hip ridge along the widest triangular turn
            hip_y = 23 if 9 <= x <= 20 else 22
            if y == hip_y and xl + 1 < x < xr - 1:
                idx = min(5, idx + 1)
            elif y >= 25:
                idx = max(1, idx - 1)
            if y == 27:
                idx = max(1, idx - 1)

            px(img, x, y, yellow[idx])

    # 3. Stepped lid & rolled pot collar in 3/4 top-down view (y=3..12)
    # Lid finial knob (y=3..5)
    hline(img, 14, 15, 3, yellow[0])
    px(img, 13, 4, yellow[0])
    px(img, 14, 4, yellow[5])
    px(img, 15, 4, yellow[4])
    px(img, 16, 4, yellow[0])

    # Upper lid tier - Step 2 (x=11..18, y=4..7)
    px(img, 12, 4, yellow[0])
    px(img, 17, 4, yellow[0])

    px(img, 11, 5, yellow[0])
    px(img, 12, 5, yellow[5])
    px(img, 13, 5, yellow[5])
    px(img, 14, 5, yellow[2])
    px(img, 15, 5, yellow[1])
    px(img, 16, 5, yellow[4])
    px(img, 17, 5, yellow[3])
    px(img, 18, 5, yellow[0])

    px(img, 11, 6, yellow[0])
    px(img, 12, 6, yellow[5])
    px(img, 13, 6, yellow[4])
    px(img, 14, 6, yellow[4])
    px(img, 15, 6, yellow[4])
    px(img, 16, 6, yellow[3])
    px(img, 17, 6, yellow[3])
    px(img, 18, 6, yellow[0])

    # Step 2 vertical riser + Lower lid tier - Step 1 back arc (y=7)
    px(img, 10, 6, yellow[0])
    px(img, 19, 6, yellow[0])

    px(img, 9, 7, yellow[0])
    px(img, 10, 7, yellow[5])
    px(img, 11, 7, yellow[4])
    px(img, 12, 7, yellow[2])
    px(img, 13, 7, yellow[2])
    px(img, 14, 7, yellow[1])
    px(img, 15, 7, yellow[1])
    px(img, 16, 7, yellow[1])
    px(img, 17, 7, yellow[0])
    px(img, 18, 7, yellow[3])
    px(img, 19, 7, yellow[3])
    px(img, 20, 7, yellow[0])

    # Step 1 wide flat top ledge (y=8)
    px(img, 9, 8, yellow[0])
    for x, idx in zip(range(10, 20), [5, 5, 4, 4, 4, 4, 3, 3, 3, 2]):
        px(img, x, 8, yellow[idx])
    px(img, 20, 8, yellow[0])

    # Step 1 front vertical step wall (y=9)
    px(img, 9, 9, yellow[0])
    for x, idx in zip(range(10, 20), [3, 2, 2, 2, 2, 1, 1, 1, 1, 1]):
        px(img, x, 9, yellow[idx])
    px(img, 20, 9, yellow[0])

    # Recessed dark lid seam (y=10)
    hline(img, 9, 20, 10, yellow[0])

    # Rolled stoneware collar lip (y=11) & neck crease (y=12)
    px(img, 9, 11, yellow[0])
    for x, idx in zip(range(10, 20), [4, 5, 4, 4, 3, 3, 3, 2, 2, 1]):
        px(img, x, 11, yellow[idx])
    px(img, 20, 11, yellow[0])

    px(img, 9, 12, yellow[0])
    for x, idx in zip(range(10, 20), [3, 3, 2, 2, 2, 2, 1, 1, 1, 1]):
        px(img, x, 12, yellow[idx])
    px(img, 20, 12, yellow[0])

    # 4. Blunt dark spout on the left shoulder (x=2..9, y=10..17)
    spout_pixels = [
        (3, 10, 0), (4, 10, 0), (5, 10, 0),
        (2, 11, 0), (3, 11, 4), (4, 11, 5), (5, 11, 4), (6, 11, 0),
        (2, 12, 0), (3, 12, 0), (4, 12, 0), (5, 12, 4), (6, 12, 4), (7, 12, 0), (8, 12, 0),
        (2, 13, 0), (3, 13, 3), (4, 13, 4), (5, 13, 5), (6, 13, 4), (7, 13, 3), (8, 13, 2), (9, 13, 0),
        (2, 14, 0), (3, 14, 2), (4, 14, 3), (5, 14, 4), (6, 14, 3), (7, 14, 2), (8, 14, 1), (9, 14, 0),
        (3, 15, 0), (4, 15, 1), (5, 15, 2), (6, 15, 2), (7, 15, 1), (8, 15, 0),
        (4, 16, 0), (5, 16, 1), (6, 16, 1), (7, 16, 1), (8, 16, 0),
        (5, 17, 0), (6, 17, 0), (7, 17, 0),
    ]
    for sx, sy, sidx in spout_pixels:
        px(img, sx, sy, darkwood[sidx])

    # 5. Large open handle on the right with clear transparent daylight window (x=20..30, y=10..23)
    # Top arch of handle (y=10..12)
    hline(img, 21, 28, 10, yellow[0])
    px(img, 20, 11, yellow[3])
    for x, idx in zip(range(21, 29), [4, 5, 5, 4, 4, 4, 3, 2]):
        px(img, x, 11, yellow[idx])
    px(img, 29, 11, yellow[0])

    px(img, 20, 12, yellow[2])
    px(img, 21, 12, yellow[3])
    hline(img, 22, 26, 12, yellow[0])
    px(img, 27, 12, yellow[4])
    px(img, 28, 12, yellow[3])
    px(img, 29, 12, yellow[2])
    px(img, 30, 12, yellow[0])

    # Vertical outer handle post (y=13..20, x=27..30) framing daylight window x=(xr+1)..26
    for y in range(13, 21):
        xr = belly_spans[y][1]
        for tx in range(xr + 1, 27):
            px(img, tx, y, TRANSPARENT)
        px(img, 27, y, yellow[0])
        px(img, 28, y, yellow[4] if y <= 17 else yellow[3])
        px(img, 29, y, yellow[2] if y <= 18 else yellow[1])
        px(img, 30, y, yellow[0])

    # Lower handle return joining broad hip (y=21..23)
    px(img, 26, 21, yellow[0])
    px(img, 27, 21, yellow[4])
    px(img, 28, 21, yellow[3])
    px(img, 29, 21, yellow[1])
    px(img, 30, 21, yellow[0])

    px(img, 25, 22, yellow[2])
    px(img, 26, 22, yellow[3])
    px(img, 27, 22, yellow[2])
    px(img, 28, 22, yellow[1])
    px(img, 29, 22, yellow[0])

    hline(img, 25, 28, 23, yellow[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_pixels = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1632)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-split-log-gameboard", (32, 32), draw_split_log_gameboard),
        ("fa-camp-saddlecloth-roll", (32, 16), draw_saddlecloth_roll),
        ("fa-camp-stoneware-coffee-pot", (32, 32), draw_stoneware_coffee_pot),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()