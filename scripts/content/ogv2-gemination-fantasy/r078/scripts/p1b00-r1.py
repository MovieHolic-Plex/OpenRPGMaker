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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


C = {name: [hex_to_rgba(col) for col in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for ramp in C.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def draw_biscuit_barrel():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    gran = C["concrete"]
    yel = C["yellow"]
    cop = C["orange"]
    shd = C["ink"]

    # Ground contact shadow
    hline(img, 4, 5, 27, shd[0])
    hline(img, 5, 20, 28, shd[0])
    hline(img, 7, 29, 29, shd[0])
    hline(img, 23, 28, 30, shd[0])

    # Hexagonal granite bin vertical front walls (3 visible facets: left, center, right)
    front_rim_y = {
        2: 9, 3: 10, 4: 11, 5: 12, 6: 13, 7: 13,
        8: 14, 9: 14, 10: 14, 11: 14, 12: 14, 13: 14, 14: 14, 15: 14, 16: 14, 17: 14,
        18: 13, 19: 13, 20: 12, 21: 11, 22: 10, 23: 9,
    }
    wall_h = 14
    for x in range(2, 24):
        yt = front_rim_y[x] + 1
        yb = front_rim_y[x] + wall_h
        for y in range(yt, yb + 1):
            if x == 2 or x == 23 or y == yb:
                col = gran[0]
            elif x <= 7:
                if y == yt:
                    col = gran[2]
                elif y == yt + 1 or x == 7:
                    col = gran[5]
                elif y == yb - 2:
                    col = gran[3]
                else:
                    col = gran[4]
            elif x <= 17:
                if y == yt:
                    col = gran[2]
                elif y == yt + 1:
                    col = gran[4]
                elif y == yb - 2:
                    col = gran[2]
                else:
                    col = gran[3]
            else:
                if y == yt or x >= 20:
                    col = gran[1]
                else:
                    col = gran[2]
            px(img, x, y, col)

    # Carved dwarven relief panel and granite grain on front facets
    hline(img, 10, 15, 18, gran[2])
    vline(img, 10, 18, 24, gran[2])
    hline(img, 11, 15, 24, gran[4])
    vline(img, 15, 19, 24, gran[4])
    px(img, 12, 20, gran[2])
    px(img, 13, 20, gran[2])
    px(img, 11, 21, gran[2])
    px(img, 12, 21, gran[4])
    px(img, 13, 21, gran[4])
    px(img, 14, 21, gran[2])
    px(img, 12, 22, gran[5])
    px(img, 13, 22, gran[2])
    for sx, sy, sc in [(4, 16, 5), (5, 20, 3), (4, 22, 5), (9, 20, 4), (16, 17, 2), (16, 23, 2), (18, 18, 1)]:
        px(img, sx, sy, gran[sc])

    # Top hexagonal granite rim (y = 4..14)
    outer_hex = {
        4: (8, 17),
        5: (6, 19),
        6: (5, 20),
        7: (4, 21),
        8: (3, 22),
        9: (2, 23),
        10: (3, 22),
        11: (4, 21),
        12: (5, 20),
        13: (6, 19),
        14: (8, 17),
    }
    for y, (xl, xr) in outer_hex.items():
        for x in range(xl, xr + 1):
            if y == 4:
                px(img, x, y, gran[0])
            elif x == xl or x == xr:
                if y <= 9:
                    px(img, x, y, gran[0])
                else:
                    px(img, x, y, gran[0] if x in (2, 23) else gran[4])
            else:
                if y == 5 and x <= 16:
                    px(img, x, y, gran[6] if x <= 12 else gran[5])
                elif x <= 8:
                    px(img, x, y, gran[6] if y <= 9 else gran[5])
                elif x <= 16:
                    px(img, x, y, gran[5] if y >= 13 else gran[4])
                else:
                    px(img, x, y, gran[4] if y >= 12 else gran[3])

    px(img, 7, 5, gran[0])
    px(img, 18, 5, gran[0])
    px(img, 7, 14, gran[4])
    px(img, 18, 14, gran[3])

    # Hollow hexagonal interior cavity (y = 6..12)
    inner_hex = {
        6: (8, 17),
        7: (7, 18),
        8: (6, 19),
        9: (5, 20),
        10: (6, 19),
        11: (7, 18),
        12: (8, 17),
    }
    for y, (xl, xr) in inner_hex.items():
        for x in range(xl, xr + 1):
            if y == 6 or x == xl or x == xr:
                px(img, x, y, gran[0])
            else:
                px(img, x, y, gran[1] if x >= 15 else gran[0])

    # Square golden biscuits stacked upright in two rows inside the bin
    # Left stack (x = 6..12)
    hline(img, 7, 11, 2, yel[0])
    px(img, 6, 3, yel[0])
    hline(img, 7, 11, 3, yel[4])
    px(img, 8, 3, yel[5])
    px(img, 12, 3, yel[0])

    hline(img, 6, 12, 4, yel[0])
    px(img, 6, 5, yel[0])
    hline(img, 7, 10, 5, yel[5])
    px(img, 11, 5, yel[4])
    px(img, 12, 5, yel[0])

    hline(img, 6, 12, 6, yel[0])
    for by in range(7, 13):
        px(img, 6, by, yel[0])
        px(img, 12, by, yel[0])
    hline(img, 7, 10, 7, yel[5])
    px(img, 11, 7, yel[4])
    rect(img, 7, 8, 11, 12, yel[3])
    vline(img, 7, 8, 11, yel[4])
    vline(img, 11, 8, 12, cop[3])
    hline(img, 8, 11, 12, yel[2])
    for dx, dy in [(8, 9), (10, 9), (8, 11), (10, 11)]:
        px(img, dx, dy, yel[1])

    # Right stack (x = 13..19)
    hline(img, 14, 18, 3, yel[0])
    px(img, 13, 4, yel[0])
    hline(img, 14, 18, 4, yel[4])
    px(img, 15, 4, yel[5])
    px(img, 19, 4, yel[0])

    hline(img, 13, 19, 5, yel[0])
    px(img, 13, 6, yel[0])
    hline(img, 14, 17, 6, yel[5])
    px(img, 18, 6, yel[3])
    px(img, 19, 6, yel[0])

    hline(img, 13, 19, 7, yel[0])
    for by in range(8, 13):
        px(img, 13, by, yel[0])
        px(img, 19, by, yel[0])
    hline(img, 14, 17, 8, yel[5])
    px(img, 18, 8, yel[4])
    rect(img, 14, 9, 18, 12, yel[3])
    vline(img, 14, 9, 11, yel[4])
    vline(img, 18, 9, 12, cop[3])
    hline(img, 14, 18, 12, yel[2])
    for dx, dy in [(15, 10), (17, 10), (15, 12), (17, 12)]:
        px(img, dx, dy, yel[1])

    # Front inner granite rim overlapping lower biscuit bases
    px(img, 6, 11, gran[0])
    px(img, 7, 12, gran[0])
    hline(img, 8, 17, 13, gran[0])
    px(img, 18, 12, gran[0])
    px(img, 19, 11, gran[0])
    px(img, 6, 12, gran[5])
    px(img, 7, 13, gran[5])
    hline(img, 8, 14, 14, gran[5])
    hline(img, 15, 17, 14, gran[4])
    px(img, 18, 13, gran[4])
    px(img, 19, 12, gran[3])

    # Shadow cast by leaning lid onto right granite facet
    vline(img, 18, 14, 26, gran[1])
    vline(img, 19, 13, 27, gran[0])

    # Thick hexagonal copper lid propped against the right side (x = 19..30, y = 9..28)
    lid_spans = {
        9: (20, 24),
        10: (19, 25),
        11: (19, 26),
        12: (19, 27),
        13: (19, 27),
        14: (20, 28),
        15: (20, 28),
        16: (20, 28),
        17: (20, 28),
        18: (21, 29),
        19: (21, 29),
        20: (21, 29),
        21: (21, 29),
        22: (22, 29),
        23: (22, 29),
        24: (22, 29),
        25: (22, 28),
        26: (23, 28),
        27: (23, 27),
        28: (24, 27),
    }
    for y, (xl, xr) in lid_spans.items():
        for x in range(xl, xr + 1):
            if y in (9, 28) or x in (xl, xr):
                col = cop[0]
            elif x <= xl + 2:
                if y <= 15:
                    col = cop[5] if x == xl + 1 else cop[4]
                elif y <= 22:
                    col = cop[4] if x == xl + 1 else cop[3]
                else:
                    col = cop[3]
            elif x == xl + 3:
                col = cop[1] if y >= 18 else cop[2]
            else:
                if y <= 14:
                    col = cop[4] if x == xl + 4 else cop[3]
                elif y <= 21:
                    col = cop[3]
                else:
                    col = cop[2] if x < xr - 1 else cop[1]
            px(img, x, y, col)

    for ox, oy in [(25, 10), (26, 11), (28, 14), (29, 18), (28, 25), (27, 27), (23, 26), (22, 22), (21, 18), (20, 14)]:
        px(img, ox, oy, cop[0])

    # Copper rivets and handle on leaning lid
    px(img, 24, 12, cop[5])
    px(img, 26, 24, cop[4])

    px(img, 28, 16, cop[0])
    px(img, 29, 16, cop[0])
    px(img, 30, 16, cop[0])
    px(img, 28, 17, cop[4])
    px(img, 29, 17, cop[5])
    px(img, 30, 17, cop[0])
    px(img, 29, 18, cop[4])
    px(img, 30, 18, cop[0])
    px(img, 29, 19, cop[3])
    px(img, 30, 19, cop[0])
    px(img, 28, 20, cop[2])
    px(img, 29, 20, cop[3])
    px(img, 30, 20, cop[0])
    px(img, 29, 21, cop[0])
    px(img, 30, 21, cop[0])

    return img


def draw_beard_braiding_chair():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    oxb = C["maple"]
    wd = C["darkwood"]
    brs = C["yellow"]
    shd = C["ink"]

    # Ground contact shadow under squat feet
    hline(img, 3, 10, 29, shd[0])
    hline(img, 21, 28, 29, shd[0])
    hline(img, 4, 9, 30, shd[0])
    hline(img, 22, 27, 30, shd[0])
    hline(img, 10, 21, 28, shd[0])

    # Squat wooden block feet and lower front rail
    rect(img, 3, 25, 9, 29, wd[0])
    rect(img, 4, 25, 8, 28, wd[3])
    vline(img, 4, 25, 28, wd[4])
    vline(img, 8, 25, 28, wd[1])
    hline(img, 4, 8, 28, wd[2])

    rect(img, 22, 25, 28, 29, wd[0])
    rect(img, 23, 25, 27, 28, wd[2])
    vline(img, 23, 25, 28, wd[3])
    vline(img, 27, 25, 28, wd[1])
    hline(img, 23, 27, 28, wd[1])

    rect(img, 8, 24, 23, 27, wd[0])
    hline(img, 9, 22, 25, wd[3])
    hline(img, 9, 22, 26, wd[2])
    for tx in (11, 15, 16, 20):
        px(img, tx, 25, brs[3])

    # Flanking wooden backrest posts with brass finials
    rect(img, 4, 3, 6, 13, wd[0])
    vline(img, 5, 4, 12, wd[3])
    px(img, 5, 3, brs[4])

    rect(img, 25, 3, 27, 13, wd[0])
    vline(img, 26, 4, 12, wd[2])
    px(img, 26, 3, brs[3])

    # Squat wide oxblood leather backrest (x = 6..25, y = 2..12)
    hline(img, 8, 23, 2, oxb[0])
    px(img, 7, 3, oxb[0])
    px(img, 24, 3, oxb[0])
    for y in range(4, 13):
        px(img, 6, y, oxb[0])
        px(img, 25, y, oxb[0])
    # Top plane of backrest (y = 3..5)
    hline(img, 8, 17, 3, oxb[5])
    hline(img, 18, 23, 3, oxb[4])
    hline(img, 7, 19, 4, oxb[4])
    hline(img, 20, 24, 4, oxb[3])
    hline(img, 7, 24, 5, oxb[3])
    # Tufted front face of backrest (y = 6..12)
    rect(img, 7, 6, 24, 12, oxb[2])
    hline(img, 7, 20, 6, oxb[3])
    vline(img, 7, 6, 11, oxb[3])
    vline(img, 24, 6, 12, oxb[1])
    hline(img, 7, 24, 12, oxb[1])
    for bx in (11, 16, 21):
        px(img, bx - 1, 8, oxb[4])
        px(img, bx, 8, oxb[1])
        px(img, bx - 1, 9, oxb[1])
        px(img, bx, 9, oxb[0])
        px(img, bx + 1, 9, oxb[3])
        px(img, bx, 10, oxb[3])

    # Oxblood seat cushion visible behind and through the U-notch
    hline(img, 8, 23, 12, oxb[0])
    rect(img, 8, 13, 23, 20, oxb[2])
    hline(img, 9, 22, 13, oxb[1])
    rect(img, 11, 14, 20, 20, oxb[1])
    hline(img, 9, 22, 24, oxb[0])

    # Left squat oxblood armrest (x = 2..8, y = 10..24)
    hline(img, 3, 7, 10, oxb[0])
    for y in range(11, 24):
        px(img, 2, y, oxb[0])
        px(img, 8, y, oxb[0])
    rect(img, 3, 11, 7, 15, oxb[4])
    vline(img, 3, 11, 14, oxb[5])
    vline(img, 7, 11, 15, oxb[3])
    rect(img, 3, 16, 7, 23, oxb[2])
    hline(img, 3, 6, 16, oxb[3])
    vline(img, 3, 16, 22, oxb[3])
    hline(img, 3, 7, 23, oxb[1])
    hline(img, 3, 7, 24, oxb[0])

    # Right squat oxblood armrest (x = 23..29, y = 10..24)
    hline(img, 24, 28, 10, oxb[0])
    for y in range(11, 24):
        px(img, 23, y, oxb[0])
        px(img, 29, y, oxb[0])
    rect(img, 24, 11, 28, 15, oxb[3])
    vline(img, 24, 11, 15, oxb[4])
    vline(img, 28, 11, 15, oxb[2])
    rect(img, 24, 16, 28, 23, oxb[2])
    vline(img, 28, 16, 23, oxb[1])
    hline(img, 24, 28, 23, oxb[1])
    hline(img, 24, 28, 24, oxb[0])
    px(img, 26, 19, brs[3])

    # Broad brass beard rest projecting from left arm across the front (x = 2..25, y = 13..24)
    # 1. Brass swivel mount clamped to left armrest
    hline(img, 3, 7, 13, brs[0])
    rect(img, 3, 14, 8, 17, brs[3])
    vline(img, 2, 14, 17, brs[0])
    hline(img, 3, 7, 14, brs[5])
    px(img, 5, 15, brs[5])
    px(img, 6, 15, brs[2])
    px(img, 5, 16, brs[1])
    px(img, 6, 16, brs[0])
    hline(img, 3, 6, 18, brs[0])

    # 2. Broad projecting brass top shelf (x = 6..25, y = 14..21)
    hline(img, 7, 13, 14, brs[0])
    hline(img, 19, 24, 14, brs[0])
    rect(img, 7, 15, 11, 21, brs[4])
    vline(img, 6, 18, 23, brs[0])
    vline(img, 7, 15, 20, brs[5])

    rect(img, 20, 15, 24, 21, brs[3])
    vline(img, 20, 15, 18, brs[4])
    vline(img, 25, 15, 23, brs[0])

    rect(img, 12, 19, 19, 21, brs[4])
    hline(img, 18, 24, 20, brs[3])
    hline(img, 17, 24, 21, brs[3])
    hline(img, 8, 16, 21, brs[5])

    # 3. Deep U-shaped notch visible from above (x = 12..19, y = 14..19)
    vline(img, 12, 15, 17, brs[0])
    px(img, 12, 18, brs[4])
    vline(img, 13, 15, 17, brs[2])
    px(img, 13, 18, brs[0])
    vline(img, 14, 15, 18, brs[0])
    vline(img, 19, 15, 17, brs[0])
    px(img, 19, 18, brs[3])
    px(img, 18, 18, brs[0])
    hline(img, 15, 17, 19, brs[0])

    # Oxblood seat cushion seen down through the deep U-notch
    hline(img, 14, 18, 14, oxb[2])
    rect(img, 15, 15, 18, 17, oxb[1])
    hline(img, 15, 17, 18, oxb[1])

    # Engraved beard-braiding guide notches along brass shelf
    for gx in (9, 11, 21, 23):
        px(img, gx, 20, brs[2])

    # 4. Thick front vertical edge of brass beard rest (y = 22..24)
    hline(img, 7, 16, 22, brs[4])
    hline(img, 17, 24, 22, brs[2])
    hline(img, 7, 17, 23, brs[2])
    hline(img, 18, 24, 23, brs[1])
    hline(img, 7, 24, 24, brs[0])

    return img


def draw_kettlebell_cradle():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    gran = C["concrete"]
    iron = C["kuro"]
    shd = C["ink"]

    # Ground contact shadow under granite cradle feet
    hline(img, 3, 14, 29, shd[0])
    hline(img, 18, 29, 29, shd[0])
    hline(img, 33, 44, 29, shd[0])
    hline(img, 4, 13, 30, shd[0])
    hline(img, 19, 28, 30, shd[0])
    hline(img, 34, 43, 30, shd[0])
    hline(img, 14, 18, 28, shd[0])
    hline(img, 29, 33, 28, shd[0])

    # Low granite cradle base and three stout plinth feet (x = 2..45, y = 14..29)
    rect(img, 2, 21, 45, 28, gran[0])
    rect(img, 3, 22, 44, 27, gran[3])
    for fx1, fx2 in [(3, 13), (19, 28), (34, 44)]:
        hline(img, fx1, fx2, 29, gran[0])
        hline(img, fx1 + 1, fx2 - 1, 28, gran[2])
        px(img, fx1 + 1, 28, gran[4])

    hline(img, 14, 18, 28, gran[0])
    hline(img, 29, 33, 28, gran[0])
    hline(img, 14, 18, 27, gran[2])
    hline(img, 29, 33, 27, gran[2])

    # Left, center, and right granite cradle bolsters
    rect(img, 2, 14, 6, 27, gran[0])
    rect(img, 3, 15, 5, 18, gran[5])
    hline(img, 3, 5, 15, gran[6])
    hline(img, 3, 5, 19, gran[6])
    rect(img, 3, 20, 5, 27, gran[4])
    vline(img, 6, 19, 23, gran[2])

    rect(img, 22, 15, 25, 27, gran[0])
    rect(img, 23, 16, 24, 19, gran[5])
    px(img, 23, 16, gran[6])
    hline(img, 23, 24, 20, gran[5])
    rect(img, 23, 21, 24, 27, gran[3])
    vline(img, 25, 21, 27, gran[2])

    rect(img, 41, 14, 45, 27, gran[0])
    rect(img, 42, 15, 44, 18, gran[4])
    vline(img, 42, 15, 18, gran[5])
    hline(img, 42, 44, 19, gran[5])
    rect(img, 42, 20, 44, 27, gran[3])
    vline(img, 44, 20, 27, gran[2])

    # Recessed stone sockets and front bevel lips
    for sx1, sx2 in [(6, 21), (26, 41)]:
        rect(img, sx1, 17, sx2, 23, gran[1])
        hline(img, sx1, sx2, 23, gran[0])
        hline(img, sx1, sx2 - 4, 24, gran[5])
        hline(img, sx2 - 3, sx2, 24, gran[4])
        rect(img, sx1, 25, sx2, 27, gran[3])
        hline(img, sx1 + 2, sx2 - 2, 26, gran[2])

    for gx, gy, gc in [
        (4, 22, 5), (4, 25, 3), (9, 25, 4), (15, 25, 2), (23, 23, 4),
        (30, 25, 4), (37, 25, 2), (43, 22, 4), (43, 25, 2),
    ]:
        px(img, gx, gy, gran[gc])

    # Two blocky iron kettlebells (Left: x = 6..21, Right: x = 26..41)
    for idx, x0 in enumerate((6, 26)):
        # 1. Blocky chamfered iron weight (y = 11..23)
        hline(img, x0 + 2, x0 + 13, 11, iron[0])
        px(img, x0 + 1, 12, iron[0])
        hline(img, x0 + 2, x0 + 13, 12, iron[5])
        px(img, x0 + 14, 12, iron[0])

        for ty in range(13, 16):
            px(img, x0, ty, iron[0])
            rect(img, x0 + 1, ty, x0 + 14, ty, iron[4])
            px(img, x0 + 1, ty, iron[5])
            px(img, x0 + 14, ty, iron[3])
            px(img, x0 + 15, ty, iron[0])

        px(img, x0, 16, iron[0])
        px(img, x0 + 1, 16, iron[5])
        hline(img, x0 + 2, x0 + 10, 16, iron[6])
        hline(img, x0 + 11, x0 + 13, 16, iron[4])
        px(img, x0 + 14, 16, iron[3])
        px(img, x0 + 15, 16, iron[0])

        for fy in range(17, 23):
            px(img, x0, fy, iron[0])
            px(img, x0 + 1, fy, iron[5] if fy <= 19 else iron[4])
            px(img, x0 + 2, fy, iron[4])
            for fx in range(x0 + 3, x0 + 13):
                px(img, fx, fy, iron[3] if fy <= 20 else iron[2])
            px(img, x0 + 13, fy, iron[2] if fy <= 19 else iron[1])
            px(img, x0 + 14, fy, iron[1])
            px(img, x0 + 15, fy, iron[0])

        px(img, x0 + 1, 22, iron[0])
        px(img, x0 + 14, 22, iron[0])
        hline(img, x0 + 1, x0 + 14, 23, iron[0])

        # Stamped weight numerals on front faces
        if idx == 0:
            vline(img, x0 + 7, 18, 21, iron[1])
            px(img, x0 + 8, 18, iron[4])
            px(img, x0 + 7, 22, iron[4])
        else:
            vline(img, x0 + 6, 18, 21, iron[1])
            vline(img, x0 + 9, 18, 21, iron[1])
            px(img, x0 + 7, 18, iron[4])
            px(img, x0 + 10, 18, iron[4])

        # 2. Thick square iron handle leaving a clear 6x4 transparent window above the weight
        hx1 = x0 + 1
        hx2 = x0 + 14

        hline(img, hx1 + 1, hx2 - 1, 2, iron[0])
        px(img, hx1, 3, iron[0])
        hline(img, hx1 + 1, hx2 - 4, 3, iron[6])
        hline(img, hx2 - 3, hx2 - 1, 3, iron[5])
        px(img, hx2, 3, iron[0])

        px(img, hx1, 4, iron[0])
        hline(img, hx1 + 1, hx2 - 3, 4, iron[5])
        hline(img, hx2 - 2, hx2 - 1, 4, iron[4])
        px(img, hx2, 4, iron[0])

        px(img, hx1, 5, iron[0])
        hline(img, hx1 + 1, hx2 - 3, 5, iron[3])
        hline(img, hx2 - 2, hx2 - 1, 5, iron[2])
        px(img, hx2, 5, iron[0])

        hline(img, hx1 + 4, hx2 - 4, 6, iron[0])

        for py in range(6, 14):
            px(img, hx1, py, iron[0])
            px(img, hx1 + 1, py, iron[5] if py <= 11 else iron[4])
            px(img, hx1 + 2, py, iron[3])
            px(img, hx1 + 3, py, iron[0] if py <= 11 else iron[2])
        hline(img, hx1 + 1, hx1 + 3, 14, iron[2])

        for py in range(6, 14):
            px(img, hx2 - 3, py, iron[0] if py <= 11 else iron[3])
            px(img, hx2 - 2, py, iron[4] if py <= 10 else iron[3])
            px(img, hx2 - 1, py, iron[2])
            px(img, hx2, py, iron[0])
        hline(img, hx2 - 3, hx2 - 1, 14, iron[2])

        rect(img, hx1 + 4, 7, hx2 - 4, 10, TRANSPARENT)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: invalid image mode {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-stone-biscuit-barrel", (32, 32), draw_biscuit_barrel()),
        ("fa-dwarven-beard-braiding-chair", (32, 32), draw_beard_braiding_chair()),
        ("fa-dwarven-kettlebell-cradle", (48, 32), draw_kettlebell_cradle()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()