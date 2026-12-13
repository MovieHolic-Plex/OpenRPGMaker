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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def oval_dist(x, y, cx, cy, rx, ry, px_exp=2.4, py_exp=2.0):
    return (abs(x - cx) / rx) ** px_exp + (abs(y - cy) / ry) ** py_exp


def is_mask_edge(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_smiths_fan_footstool():
    """32x16 px: Low rectangular oak footstool with scorched top and broad iron end plates spreading into fan-shaped feet."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    brick = PAL["brick"]

    # Contact shadows under the two splayed fan feet
    hline(img, 1, 11, 13, asphalt[0])
    hline(img, 2, 10, 14, ink[0])
    hline(img, 3, 9, 15, asphalt[0])

    hline(img, 20, 30, 13, asphalt[0])
    hline(img, 21, 29, 14, ink[0])
    hline(img, 22, 28, 15, asphalt[0])

    # Central oak slab (x=9..22, y=1..10): 3/4 top plane y=1..6, front face y=7..10
    draw.rectangle([9, 2, 22, 5], fill=wood[5])
    hline(img, 9, 13, 1, wood[0])
    hline(img, 14, 17, 1, dwood[0])
    hline(img, 18, 22, 1, wood[0])

    # Wood top shading & plank grain
    hline(img, 9, 12, 2, wood[5])
    hline(img, 19, 22, 2, wood[4])
    hline(img, 9, 11, 3, cedar[4])
    hline(img, 20, 22, 3, wood[5])
    hline(img, 9, 22, 4, wood[4])
    px(img, 10, 4, wood[3])
    px(img, 20, 4, wood[3])
    hline(img, 9, 12, 5, wood[6])
    hline(img, 19, 22, 5, wood[5])

    # Front-top oak bevel (y=6)
    hline(img, 9, 12, 6, cedar[5])
    hline(img, 13, 18, 6, wood[5])
    hline(img, 19, 21, 6, wood[6])
    px(img, 22, 6, wood[5])

    # Scorched burn patch across center of oak top (x=11..20, y=2..6)
    scorch_rows = {
        2: [(12, wood[3]), (13, dwood[2]), (14, dwood[0]), (15, dwood[0]), (16, dwood[1]), (17, dwood[0]), (18, dwood[2]), (19, wood[3])],
        3: [(11, wood[3]), (12, dwood[2]), (13, dwood[0]), (14, dwood[0]), (15, asphalt[2]), (16, dwood[0]), (17, dwood[0]), (18, dwood[1]), (19, dwood[3]), (20, wood[3])],
        4: [(11, wood[2]), (12, dwood[1]), (13, dwood[0]), (14, brick[1]), (15, dwood[0]), (16, dwood[0]), (17, asphalt[1]), (18, dwood[1]), (19, wood[2])],
        5: [(12, wood[3]), (13, dwood[2]), (14, dwood[1]), (15, dwood[0]), (16, dwood[1]), (17, dwood[2]), (18, wood[3])],
        6: [(13, wood[3]), (14, dwood[2]), (15, dwood[1]), (16, dwood[2]), (17, wood[3])],
    }
    for y, entries in scorch_rows.items():
        for x, col in entries:
            px(img, x, y, col)

    # Oak front face (y=7..10)
    hline(img, 9, 22, 7, wood[4])
    hline(img, 14, 16, 7, dwood[3])
    px(img, 13, 7, wood[3])
    px(img, 17, 7, wood[3])
    px(img, 22, 7, wood[3])

    hline(img, 9, 22, 8, wood[3])
    px(img, 10, 8, wood[4])
    px(img, 11, 8, wood[4])
    px(img, 15, 8, wood[2])
    px(img, 16, 8, wood[2])
    px(img, 20, 8, wood[2])
    px(img, 21, 8, wood[2])

    hline(img, 10, 17, 9, wood[2])
    hline(img, 18, 21, 9, wood[1])
    hline(img, 10, 21, 10, wood[0])

    # Left broad iron end plate (x=4..8, y=1..8) + bolted tabs at x=9
    hline(img, 5, 8, 1, kuro[0])
    for y in range(2, 9):
        px(img, 4, y, kuro[0])
        px(img, 8, y, kuro[1])
    for y in range(2, 6):
        px(img, 5, y, steel[5])
        px(img, 6, y, steel[4])
        px(img, 7, y, steel[4])
    px(img, 6, 3, steel[6])
    px(img, 6, 4, steel[2])
    px(img, 7, 5, steel[5])
    # Bolted strap tabs gripping oak
    px(img, 9, 3, steel[4])
    px(img, 9, 4, kuro[1])
    px(img, 9, 8, steel[3])

    # Left iron bevel (y=6) & front plate (y=7..8)
    px(img, 5, 6, steel[6])
    px(img, 6, 6, steel[6])
    px(img, 7, 6, steel[5])
    px(img, 5, 7, steel[4])
    px(img, 6, 7, steel[3])
    px(img, 7, 7, steel[2])
    px(img, 5, 8, steel[3])
    px(img, 6, 8, steel[5])
    px(img, 7, 8, steel[2])

    # Left fan-shaped foot below front edge (y=9..14, flaring x=3..9 -> x=1..11)
    left_fan = {
        9: (3, [kuro[0], steel[5], steel[4], steel[3], steel[4], steel[2], kuro[0]]),
        10: (2, [kuro[0], steel[5], kuro[2], steel[5], steel[4], kuro[2], steel[4], steel[2], kuro[0]]),
        11: (1, [kuro[0], steel[6], steel[4], kuro[1], steel[5], kuro[1], steel[4], kuro[1], steel[3], steel[2], kuro[0]]),
        12: (1, [kuro[0], steel[5], steel[3], kuro[1], steel[5], kuro[1], steel[4], kuro[1], steel[3], kuro[2], kuro[0]]),
        13: (2, [kuro[0], kuro[0], steel[3], steel[4], kuro[0], steel[3], steel[2], kuro[0], kuro[0]]),
        14: (4, [kuro[0], kuro[0], ink[0], kuro[0], kuro[0]]),
    }
    for y, (x_start, cols) in left_fan.items():
        for i, col in enumerate(cols):
            px(img, x_start + i, y, col)

    # Right broad iron end plate (x=23..27, y=1..8) + bolted tabs at x=22
    hline(img, 23, 26, 1, kuro[0])
    for y in range(2, 9):
        px(img, 23, y, kuro[1])
        px(img, 27, y, kuro[0])
    for y in range(2, 6):
        px(img, 24, y, steel[5] if y <= 3 else steel[4])
        px(img, 25, y, steel[4])
        px(img, 26, y, steel[3])
    px(img, 25, 3, steel[5])
    px(img, 25, 4, steel[2])
    px(img, 22, 3, steel[3])
    px(img, 22, 4, kuro[1])
    px(img, 22, 8, steel[2])

    # Right iron bevel (y=6) & front plate (y=7..8)
    px(img, 24, 6, steel[5])
    px(img, 25, 6, steel[5])
    px(img, 26, 6, steel[4])
    px(img, 24, 7, steel[4])
    px(img, 25, 7, steel[3])
    px(img, 26, 7, steel[2])
    px(img, 24, 8, steel[3])
    px(img, 25, 8, steel[4])
    px(img, 26, 8, steel[2])

    # Right fan-shaped foot below front edge (y=9..14, flaring x=22..28 -> x=20..30)
    right_fan = {
        9: (22, [kuro[0], steel[4], steel[4], steel[3], steel[3], steel[2], kuro[0]]),
        10: (21, [kuro[0], steel[5], steel[3], kuro[2], steel[4], steel[3], kuro[2], steel[2], kuro[0]]),
        11: (20, [kuro[0], steel[5], steel[3], kuro[1], steel[4], kuro[1], steel[4], kuro[1], steel[3], steel[2], kuro[0]]),
        12: (20, [kuro[0], steel[4], steel[3], kuro[1], steel[4], kuro[1], steel[3], kuro[1], steel[2], kuro[2], kuro[0]]),
        13: (21, [kuro[0], kuro[0], steel[3], steel[4], kuro[0], steel[3], steel[2], kuro[0], kuro[0]]),
        14: (23, [kuro[0], kuro[0], ink[0], kuro[0], kuro[0]]),
    }
    for y, (x_start, cols) in right_fan.items():
        for i, col in enumerate(cols):
            px(img, x_start + i, y, col)

    return img


def draw_iron_umbrella_canopy():
    """32x48 px: Giant folded tin parasol leaning tip-down against an oak block, hooked brass handle, broad overlapping folds, flared front edge."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    kawara = PAL["kawara"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows
    draw.rectangle([15, 42, 30, 43], fill=asphalt[0])
    hline(img, 16, 29, 42, ink[0])
    hline(img, 17, 28, 44, asphalt[0])

    hline(img, 5, 16, 44, asphalt[0])
    hline(img, 4, 13, 45, asphalt[0])
    hline(img, 6, 11, 45, ink[0])
    hline(img, 5, 10, 46, asphalt[0])

    # 2. Sturdy 3/4-view Oak Block (x=15..30, y=20..42)
    # Top plane: y=20..28 (9px), Front face: y=29..42 (14px) -> 39% top plane
    hline(img, 16, 29, 20, wood[0])
    for y in range(21, 28):
        px(img, 15, y, wood[0])
        px(img, 30, y, wood[0])
        for x in range(16, 30):
            dist = math.hypot((x - 23.0) * 0.75, (y - 24.0) * 1.35)
            ring = int(round(dist))
            if ring in (2, 5):
                col = wood[4]
            elif x < 21 and y < 24:
                col = cedar[4]
            elif x > 26:
                col = wood[5]
            else:
                col = wood[6]
            px(img, x, y, col)
    px(img, 23, 24, wood[3])
    px(img, 24, 24, wood[4])

    # Oak top front bevel (y=28)
    px(img, 15, 28, wood[0])
    hline(img, 16, 23, 28, cedar[5])
    hline(img, 24, 27, 28, wood[6])
    hline(img, 28, 29, 28, wood[5])
    px(img, 30, 28, wood[0])

    # Oak front face (y=29..42)
    for y in range(29, 42):
        px(img, 15, y, wood[0])
        px(img, 30, y, wood[0])
        for x in range(16, 30):
            if x <= 19:
                col = wood[4]
            elif x <= 25:
                col = wood[3]
            elif x <= 28:
                col = wood[2]
            else:
                col = wood[1]
            if y == 29 and x <= 25:
                col = wood[4]
            if y >= 40:
                col = wood[2] if x <= 23 else wood[1]
            px(img, x, y, col)

    # Vertical wood grain & check splits on oak block front
    for y in range(29, 37):
        px(img, 23, y, wood[1] if y < 34 else wood[2])
        if y < 35:
            px(img, 24, y, wood[4])
    for y in range(34, 41):
        px(img, 27, y, wood[1])
    for y in range(31, 39):
        px(img, 20, y, wood[3])
    hline(img, 16, 29, 42, wood[0])

    # Diagonal cast shadow from the leaning parasol across the left side of the oak block
    for y in range(21, 42):
        shadow_limit = int(round(22.5 - (y - 21) * 0.24))
        for x in range(16, min(30, shadow_limit + 1)):
            if y <= 27:
                px(img, x, y, wood[3] if x == shadow_limit else wood[2])
            elif y == 28:
                px(img, x, y, wood[4] if x == shadow_limit else wood[3])
            else:
                px(img, x, y, wood[2] if x == shadow_limit else wood[1])

    # 3. Hooked Brass Handle & Top Ferrule Collar (x=13..27, y=2..13)
    brass_map = {
        "0": yellow[0],
        "1": yellow[1],
        "2": yellow[2],
        "3": yellow[3],
        "4": yellow[4],
        "5": yellow[5],
    }
    handle_rows = [
        ".....000000....",
        "....04554430...",
        "...0453211340..",
        "...0530...0430.",
        "..04520...0420.",
        "..05310...0320.",
        "..0430....04310",
        ".04520....03210",
        ".05310.....000.",
        ".04320.........",
        "0454320........",
        "0243210........",
    ]
    for dy, row in enumerate(handle_rows):
        y = 2 + dy
        for dx, ch in enumerate(row):
            if ch in brass_map:
                px(img, 13 + dx, y, brass_map[ch])

    # 4. Giant Folded Tin Parasol Canopy (y=14..39) with 4 broad overlapping folds & 1 flared front edge
    bounds = {
        14: (12, 19),
        15: (11, 19),
        16: (11, 20),
        17: (10, 20),
        18: (10, 20),
        19: (9, 20),
        20: (9, 20),
        21: (8, 19),
        22: (8, 19),
        23: (7, 19),
        24: (7, 18),
        25: (6, 18),
        26: (5, 18),
        27: (5, 17),
        28: (4, 17),
        29: (3, 17),
        30: (3, 16),
        31: (2, 16),
        32: (2, 16),
        33: (2, 16),
        34: (2, 16),
        35: (2, 16),
        36: (3, 15),
        37: (4, 14),
        38: (6, 12),
        39: (8, 11),
    }

    canopy_mask = [[False] * w for _ in range(h)]
    fold_grid = [[0] * w for _ in range(h)]

    for y, (xl, xr) in bounds.items():
        t = (y - 14) / 25.0
        seam_a = int(round(13.5 - 8.5 * (t / 0.56))) if y < 28 else xl - 1
        seam_b = int(round(15.6 - 3.8 * t))
        seam_c = int(round(17.6 - 3.6 * t))
        for x in range(xl, xr + 1):
            canopy_mask[y][x] = True
            if y < 28 and x <= seam_a:
                fold_grid[y][x] = 1
            elif x <= seam_b or y >= 38:
                fold_grid[y][x] = 2  # Broad prominent flared front fold
            elif x <= seam_c or y == 37:
                fold_grid[y][x] = 3
            else:
                fold_grid[y][x] = 4

    for y in range(14, 40):
        xl, xr = bounds[y]
        t = (y - 14) / 25.0
        seam_a = int(round(13.5 - 8.5 * (t / 0.56))) if y < 28 else xl - 1
        seam_b = int(round(15.6 - 3.8 * t))
        seam_c = int(round(17.6 - 3.6 * t))

        for x in range(xl, xr + 1):
            # Check outer silhouette outline (connected cleanly to collar at y=13 and tip at y=40)
            on_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny == 13 and 13 <= nx <= 19:
                    continue
                if ny == 40 and 7 <= nx <= 11:
                    continue
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not canopy_mask[ny][nx]:
                    on_edge = True
                    break

            if on_edge:
                px(img, x, y, steel[0])
                continue

            fid = fold_grid[y][x]
            if fid == 1:
                col = cwhite[4] if x <= xl + 1 else (steel[6] if x == xl + 2 else steel[5])
                if x == seam_a:
                    col = steel[2]
            elif fid == 2:
                # Broad overlapping front fold flaring outward
                span = max(1, seam_b - max(xl, seam_a))
                pos = (x - max(xl, seam_a)) / span
                if pos < 0.25:
                    col = cwhite[4]
                elif pos < 0.55:
                    col = steel[6]
                elif pos < 0.85:
                    col = steel[5]
                else:
                    col = steel[4]
                if x == seam_b and y <= 37:
                    col = steel[6]
                # 3/4 top-lit shoulder near collar
                if y <= 16:
                    col = cwhite[4] if x <= 15 else steel[6]
                # Bright 3/4 curled bevel along the flared lower-front edge
                if y >= 33 and (not canopy_mask[y + 1][x] or (y + 2 < h and not canopy_mask[y + 2][x])):
                    col = cwhite[4] if x <= 8 else steel[6]
            elif fid == 3:
                if x == seam_b + 1:
                    col = steel[1]  # Crisp overlap shadow cast by Fold 2
                elif x == seam_c:
                    col = steel[4]
                else:
                    col = steel[4] if y < 24 else steel[3]
            else:
                if x == seam_c + 1:
                    col = steel[1]  # Overlap crease shadow cast by Fold 3
                else:
                    col = steel[2] if y < 26 else kawara[2]

            # Staggered sheet-tin horizontal lap seam & rivets
            lap_y = 23 + (fid - 2)
            if y == lap_y and x != seam_b + 1 and x != seam_c + 1:
                col = steel[2] if fid >= 3 else steel[3]
            elif y == lap_y + 1 and fid <= 2 and x < seam_b:
                col = cwhite[4]

            px(img, x, y, col)

    # Rivets along overlapping tin fold seam
    for rx_pos, ry_pos in ((14, 18), (13, 26), (11, 33), (6, 31)):
        px(img, rx_pos, ry_pos, cwhite[4])
        px(img, rx_pos, ry_pos + 1, steel[2])

    # 5. Tapered metal ferrule/tip planted tip-down (y=40..45)
    tip_rows = {
        40: (7, [steel[0], steel[5], steel[4], steel[2], steel[0]]),
        41: (7, [steel[0], cwhite[4], steel[3], steel[0]]),
        42: (7, [steel[0], steel[5], steel[2], steel[0]]),
        43: (7, [steel[0], steel[4], steel[0]]),
        44: (7, [steel[0], steel[3], steel[0]]),
        45: (7, [steel[0], steel[0]]),
    }
    for y, (xs, cols) in tip_rows.items():
        for i, col in enumerate(cols):
            px(img, xs + i, y, col)

    return img


def draw_copper_fish_kettle():
    """48x32 px: Long oval copper cooking pot on short feet, flat lid slid halfway back exposing dark opening between squared end handles."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    orange = PAL["orange"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under kettle and feet
    for y in range(25, 31):
        for x in range(7, 41):
            d = oval_dist(x, y, 23.5, 28.0, 16.0, 2.3)
            if d <= 1.0:
                px(img, x, y, ink[0] if d < 0.62 else asphalt[0])

    # Subtle rear/outer corner foot tips peeking at (x=8..10, y=22..25) and (x=37..39, y=22..25)
    for fx, fy, c in (
        (8, 23, kuro[0]), (9, 23, steel[2]), (8, 24, kuro[0]), (9, 24, kuro[2]), (10, 24, kuro[0]), (8, 25, kuro[0]), (9, 25, kuro[0]),
        (38, 23, kuro[2]), (39, 23, kuro[0]), (37, 24, kuro[0]), (38, 24, kuro[1]), (39, 24, kuro[0]), (38, 25, kuro[0]), (39, 25, kuro[0]),
    ):
        px(img, fx, fy, c)

    # 2. Build masks for long oval copper pot body, rolled top rim, and dark opening
    pot_mask = [[False] * w for _ in range(h)]
    top_mask = [[False] * w for _ in range(h)]
    open_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            in_top = oval_dist(x, y, 23.5, 12.5, 16.5, 5.0) <= 1.0
            in_cyl = (12.5 <= y <= 21.2) and (abs(x - 23.5) <= 16.5 - 0.6 * ((y - 12.5) / 8.7))
            in_bot = (y > 21.2) and (oval_dist(x, y, 23.5, 21.2, 15.9, 5.0) <= 1.0)
            if in_top or in_cyl or in_bot:
                pot_mask[y][x] = True
            if in_top:
                top_mask[y][x] = True
            if oval_dist(x, y, 23.5, 12.7, 14.3, 3.5) <= 1.0:
                open_mask[y][x] = True

    # Render copper pot body, rolled rim, and exposed dark interior
    for y in range(h):
        for x in range(w):
            if not pot_mask[y][x]:
                continue

            if is_mask_edge(pot_mask, x, y, w, h):
                px(img, x, y, orange[0] if y <= 13 else brick[0])
                continue

            if top_mask[y][x]:
                if open_mask[y][x]:
                    if is_mask_edge(open_mask, x, y, w, h):
                        if y <= 12:
                            px(img, x, y, orange[1])
                        else:
                            px(img, x, y, orange[3] if x < 28 else orange[2])
                    else:
                        if y <= 10:
                            px(img, x, y, brick[1])
                        elif y == 11:
                            px(img, x, y, ink[1])
                        else:
                            col = kuro[0] if (x + y) % 3 == 0 else ink[0]
                            if 17 <= x <= 21 and y == 14:
                                col = ink[1]
                            px(img, x, y, col)
                else:
                    # Rolled copper rim top surface
                    front_lip = (y + 1 < h) and pot_mask[y + 1][x] and (not top_mask[y + 1][x])
                    if front_lip:
                        col = orange[5] if x <= 26 else (orange[4] if x <= 34 else orange[3])
                    else:
                        col = orange[5] if x <= 20 else (orange[4] if x <= 32 else orange[3])
                    px(img, x, y, col)
            else:
                # Vertical curved copper kettle front wall
                u = (x - 7.0) / 33.0
                under_rim = (y - 1 >= 0) and top_mask[y - 1][x]
                near_bottom = (y + 2 < h) and (not pot_mask[y + 2][x])

                if under_rim:
                    col = orange[2] if 0.14 <= u <= 0.48 else orange[1]
                elif near_bottom:
                    col = orange[1] if u < 0.72 else brick[2]
                else:
                    if u < 0.12:
                        col = orange[3]
                    elif u < 0.20:
                        col = orange[4]
                    elif u < 0.28:
                        col = orange[5]  # Burnished vertical highlight
                    elif u < 0.42:
                        col = orange[4]
                    elif u < 0.60:
                        col = orange[3]
                    elif u < 0.74:
                        col = rooftile[4]
                    elif u < 0.86:
                        col = orange[2]
                    elif u < 0.94:
                        col = orange[1]
                    else:
                        col = orange[2]  # Subtle right-edge reflected light

                    # Subtle hammered copper dimple texture & mid-wall stamped bead rib
                    if y == 21 and 10 <= x <= 37:
                        col = orange[5] if u < 0.45 else (orange[4] if u < 0.75 else orange[2])
                    elif y == 22 and 10 <= x <= 37:
                        col = orange[2] if u < 0.50 else orange[1]
                    elif (x * 7 + y * 13) % 11 == 0 and 0.30 <= u <= 0.72:
                        col = orange[4] if u < 0.52 else rooftile[3]

                px(img, x, y, col)

    # 3. Flat oval copper lid slid halfway back & slightly right (center=(26.0, 7.5))
    lid_mask = [[False] * w for _ in range(h)]
    lid_inner = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if oval_dist(x, y, 26.0, 7.5, 14.8, 4.5) <= 1.0:
                lid_mask[y][x] = True
            if oval_dist(x, y, 26.0, 7.5, 12.8, 3.0) <= 1.0:
                lid_inner[y][x] = True

    # Cast shadow from slid-back lid into the dark opening and onto the copper rim
    for y in range(1, h):
        for x in range(w):
            if not lid_mask[y][x] and lid_mask[y - 1][x] and pot_mask[y][x]:
                if open_mask[y][x]:
                    px(img, x, y, kuro[0])
                    if y + 1 < h and open_mask[y + 1][x]:
                        px(img, x, y + 1, kuro[0])
                else:
                    px(img, x, y, orange[0])

    # Render flat copper lid
    for y in range(h):
        for x in range(w):
            if not lid_mask[y][x]:
                continue
            if is_mask_edge(lid_mask, x, y, w, h):
                px(img, x, y, orange[0] if y <= 7 else brick[0])
            elif not lid_inner[y][x]:
                # Raised outer lid flange
                col = orange[5] if x <= 26 else (orange[4] if x <= 35 else orange[3])
                px(img, x, y, col)
            else:
                # Flat recessed lid top surface with diagonal metallic sheen
                top_groove = (y - 1 >= 0) and (not lid_inner[y - 1][x])
                sheen = x + 2 * y
                if top_groove and y <= 6:
                    col = orange[2]
                elif 32 <= sheen <= 35:
                    col = orange[5]
                elif x < 23:
                    col = orange[4]
                elif x < 33:
                    col = orange[3]
                else:
                    col = orange[2]
                px(img, x, y, col)

    # Small squared forged-iron loop handle on top of the flat lid (x=23..29, y=4..7)
    hline(img, 24, 28, 4, kuro[0])
    px(img, 23, 5, kuro[0])
    px(img, 24, 5, steel[6])
    px(img, 25, 5, steel[6])
    px(img, 26, 5, steel[5])
    px(img, 27, 5, steel[5])
    px(img, 28, 5, steel[4])
    px(img, 29, 5, kuro[0])

    px(img, 23, 6, kuro[0])
    px(img, 24, 6, steel[4])
    hline(img, 25, 27, 6, kuro[0])
    px(img, 28, 6, steel[3])
    px(img, 29, 6, kuro[0])

    px(img, 23, 7, kuro[0])
    px(img, 24, 7, kuro[0])
    hline(img, 25, 27, 7, orange[1])
    px(img, 28, 7, kuro[0])
    px(img, 29, 7, kuro[0])

    # 4. Front two short forged-iron feet (x=12..16 and x=31..35, y=24..29)
    left_foot = {
        24: (14, [kuro[0], kuro[0]]),
        25: (13, [kuro[0], steel[4], steel[3], kuro[0]]),
        26: (13, [kuro[0], steel[5], steel[2], kuro[0]]),
        27: (12, [kuro[0], steel[5], steel[4], kuro[2], kuro[0]]),
        28: (12, [kuro[0], steel[4], steel[2], kuro[0]]),
        29: (12, [kuro[0], kuro[0], kuro[0], kuro[0]]),
    }
    for y, (xs, cols) in left_foot.items():
        for i, col in enumerate(cols):
            px(img, xs + i, y, col)

    right_foot = {
        24: (32, [kuro[0], kuro[0]]),
        25: (31, [kuro[0], steel[4], steel[2], kuro[0]]),
        26: (31, [kuro[0], steel[4], kuro[2], kuro[0]]),
        27: (31, [kuro[0], steel[3], steel[3], kuro[2], kuro[0]]),
        28: (32, [kuro[0], steel[3], kuro[2], kuro[0]]),
        29: (32, [kuro[0], kuro[0], kuro[0], kuro[0]]),
    }
    for y, (xs, cols) in right_foot.items():
        for i, col in enumerate(cols):
            px(img, xs + i, y, col)

    # 5. Two Squared End Handles (left x=1..9, right x=38..46, y=10..18)
    ih_map = {
        "0": kuro[0],
        "1": kuro[2],
        "2": steel[2],
        "3": steel[3],
        "4": steel[4],
        "5": steel[5],
        "6": steel[6],
    }
    left_handle = [
        "00000000.",
        "056665440",
        "040000350",
        "050...0..",
        "040...0..",
        "040...0..",
        "030000340",
        "033322210",
        "00000000.",
    ]
    for dy, row in enumerate(left_handle):
        y = 10 + dy
        for dx, ch in enumerate(row):
            x = 1 + dx
            if ch in ih_map:
                px(img, x, y, ih_map[ch])
            elif ch == "." and 4 <= x <= 6 and 13 <= y <= 15:
                px(img, x, y, (0, 0, 0, 0))

    right_handle = [
        ".00000000",
        "044555430",
        "043000030",
        "..0...030",
        "..0...030",
        "..0...020",
        "032000020",
        "022211110",
        ".00000000",
    ]
    for dy, row in enumerate(right_handle):
        y = 10 + dy
        for dx, ch in enumerate(row):
            x = 38 + dx
            if ch in ih_map:
                px(img, x, y, ih_map[ch])
            elif ch == "." and 41 <= x <= 43 and 13 <= y <= 15:
                px(img, x, y, (0, 0, 0, 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-smiths-fan-footstool", (32, 16), draw_smiths_fan_footstool()),
        ("fa-iron-umbrella-canopy", (32, 48), draw_iron_umbrella_canopy()),
        ("fa-copper-fish-kettle", (48, 32), draw_copper_fish_kettle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()