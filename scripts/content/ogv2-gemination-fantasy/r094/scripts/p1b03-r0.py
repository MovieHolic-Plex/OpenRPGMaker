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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def outline_4conn(mask_set, width, height):
    out = set()
    for (x, y) in mask_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in mask_set:
                out.add((nx, ny))
    return out


def point_in_triangle(px, py, a, b, c):
    def edge(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    pt = (px + 0.5, py + 0.5)
    d1 = edge(pt, a, b)
    d2 = edge(pt, b, c)
    d3 = edge(pt, c, a)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def draw_date_palm_sugar_paddle():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    orange = PAL["orange"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the rack foot
    hline(img, 4, 28, 45, ink[0])
    hline(img, 3, 9, 44, ink[0])
    hline(img, 22, 29, 44, ink[0])
    hline(img, 11, 20, 44, ink[0])
    hline(img, 6, 27, 46, ink[1])
    put(img, 3, 45, ink[1])
    put(img, 29, 45, ink[1])
    put(img, 29, 43, ink[1])
    put(img, 30, 44, ink[1])

    # 2. Broad wooden foot of the freestanding rack (3/4 top-down)
    # Top plane (y = 32..39)
    hline(img, 5, 26, 32, wood[0])

    put(img, 4, 33, wood[0])
    hline(img, 5, 17, 33, wood[6])
    hline(img, 18, 26, 33, wood[5])
    put(img, 27, 33, wood[0])

    put(img, 3, 34, wood[0])
    put(img, 4, 34, wood[6])
    hline(img, 5, 19, 34, wood[5])
    hline(img, 20, 27, 34, wood[4])
    put(img, 28, 34, wood[0])

    for y in range(35, 39):
        put(img, 2, y, wood[0])
        put(img, 3, y, wood[6] if y <= 37 else wood[5])
        hline(img, 4, 16, y, wood[5])
        hline(img, 17, 24, y, wood[4])
        hline(img, 25, 28, y, wood[3])
        put(img, 29, y, wood[0])

    # Wood plank grain on top plane
    hline(img, 6, 11, 35, wood[4])
    hline(img, 19, 25, 36, wood[3])
    hline(img, 5, 10, 37, wood[4])
    hline(img, 21, 27, 38, wood[2])

    # Front edge highlight of top plane (y = 39)
    put(img, 2, 39, wood[0])
    hline(img, 3, 15, 39, wood[6])
    hline(img, 16, 23, 39, wood[5])
    hline(img, 24, 28, 39, wood[4])
    put(img, 29, 39, wood[0])

    # Front vertical face of broad wooden foot (y = 40..44) with carved trestle arch
    for y in range(40, 43):
        put(img, 2, y, wood[0])
        hline(img, 3, 11, y, wood[3])
        hline(img, 12, 21, y, wood[2])
        hline(img, 22, 28, y, wood[1])
        put(img, 29, y, wood[0])

    hline(img, 4, 10, 41, wood[4])
    hline(img, 13, 18, 41, wood[3])
    hline(img, 23, 27, 40, wood[2])

    # Trestle corner feet at y = 43..44
    put(img, 2, 43, wood[0])
    hline(img, 3, 6, 43, wood[3])
    hline(img, 7, 9, 43, wood[2])
    put(img, 10, 43, wood[0])
    hline(img, 11, 20, 43, wood[0])
    put(img, 21, 43, wood[0])
    hline(img, 22, 25, 43, wood[2])
    hline(img, 26, 28, 43, wood[1])
    put(img, 29, 43, wood[0])

    hline(img, 3, 9, 44, wood[0])
    hline(img, 22, 28, 44, wood[0])

    # 3. Upright post & base mortise collar (x = 10..21, y = 1..35)
    # Base collar sitting on foot
    hline(img, 11, 20, 31, wood[0])
    put(img, 10, 32, wood[0])
    hline(img, 11, 16, 32, wood[5])
    hline(img, 17, 20, 32, wood[4])
    put(img, 21, 32, wood[0])
    for y in (33, 34):
        put(img, 10, y, wood[0])
        hline(img, 11, 15, y, wood[3])
        hline(img, 16, 20, y, wood[2])
        put(img, 21, y, wood[0])
    hline(img, 11, 20, 35, wood[0])

    # Upright column with 3/4 top end-grain cap (y = 1..31)
    hline(img, 12, 19, 1, wood[0])
    # Top plane of post (y = 2..4)
    put(img, 11, 2, wood[0])
    hline(img, 12, 17, 2, wood[6])
    hline(img, 18, 19, 2, wood[5])
    put(img, 20, 2, wood[0])

    put(img, 11, 3, wood[0])
    put(img, 12, 3, wood[6])
    hline(img, 13, 17, 3, wood[5])
    put(img, 15, 3, wood[4])
    put(img, 16, 3, wood[4])
    hline(img, 18, 19, 3, wood[4])
    put(img, 20, 3, wood[0])

    put(img, 11, 4, wood[0])
    hline(img, 12, 16, 4, wood[6])
    hline(img, 17, 19, 4, wood[5])
    put(img, 20, 4, wood[0])

    # Vertical post front face (y = 5..31)
    for y in range(5, 32):
        put(img, 11, y, wood[0])
        if 15 <= y <= 31:
            # Deep cast shadow behind the hanging candy strands & under hook
            hline(img, 12, 15, y, wood[2])
            hline(img, 16, 19, y, wood[1])
        else:
            hline(img, 12, 13, y, wood[5])
            hline(img, 14, 16, y, wood[4])
            hline(img, 17, 18, y, wood[3])
            put(img, 19, y, wood[2])
        put(img, 20, y, wood[0])
    vline(img, 15, 5, 8, wood[3])

    # 4. Cast shadows of the two thick candy ends on the broad wooden foot
    hline(img, 5, 14, 38, wood[3])
    hline(img, 18, 27, 38, wood[2])
    hline(img, 6, 14, 39, wood[4])
    hline(img, 18, 27, 39, wood[3])

    # 5. Heavy amber loop of date candy folding over the hook, two thick ends touching foot
    candy = set()
    # Top arch folded over hook (y = 8..14)
    for x in range(10, 22):
        candy.add((x, 8))
    for x in range(8, 24):
        candy.add((x, 9))
    for y in range(10, 14):
        for x in range(7, 25):
            candy.add((x, y))
    for x in range(7, 13):
        candy.add((x, 14))
    for x in range(19, 25):
        candy.add((x, 14))

    # Left thick hanging paddle-end (y = 15..37)
    for y in range(15, 23):
        for x in range(7, 13):
            candy.add((x, y))
    for y in range(23, 35):
        for x in range(6, 13):
            candy.add((x, y))
    # Heavy pooled end touching the broad wooden foot
    for y in (35, 36):
        for x in range(5, 14):
            candy.add((x, y))
    for x in range(6, 13):
        candy.add((x, 37))

    # Right thick hanging paddle-end (y = 15..37)
    for y in range(15, 23):
        for x in range(19, 25):
            candy.add((x, y))
    for y in range(23, 35):
        for x in range(19, 26):
            candy.add((x, y))
    # Heavy pooled end touching the broad wooden foot
    for y in (35, 36):
        for x in range(18, 27):
            candy.add((x, y))
    for x in range(19, 26):
        candy.add((x, 37))

    # Outline candy in orange[0]
    for (ox, oy) in outline_4conn(candy, w, h):
        put(img, ox, oy, orange[0])

    # Shade candy volume (top-left light, glossy pulled-sugar twists, heavy bottom folds)
    for (x, y) in sorted(candy):
        if y <= 13:
            # Broad top plane of the folded candy arch
            if y <= 9 and x <= 16:
                col = orange[5]
            elif y <= 11 and x <= 19:
                col = orange[4]
            elif x <= 21 and y <= 12:
                col = orange[3]
            else:
                col = orange[2]
        elif x <= 14:
            # Left thick strand
            left_edge = 7 if y < 23 else (6 if y < 35 else 5)
            rel = x - left_edge
            if y >= 35:
                # Compression fold touching the wooden foot
                if y == 35:
                    col = orange[2] if rel >= 5 else orange[3]
                elif y == 36:
                    col = orange[5] if rel in (1, 2) else (orange[4] if rel <= 5 else orange[2])
                else:
                    col = orange[2] if rel <= 3 else orange[1]
            else:
                if rel == 0:
                    col = orange[4]
                elif rel == 1:
                    col = orange[5] if (y % 7 in (0, 1, 2)) else orange[4]
                elif rel in (2, 3):
                    col = orange[4] if ((x + y) % 6 in (0, 1)) else orange[3]
                elif rel == 4:
                    col = orange[3] if ((x + y) % 6 == 0) else orange[2]
                else:
                    col = orange[1] if y > 26 else orange[2]
        else:
            # Right thick strand (shaded slightly deeper on right side)
            left_edge = 19 if y < 35 else 18
            rel = x - left_edge
            if y >= 35:
                if y == 35:
                    col = orange[1] if rel >= 5 else orange[2]
                elif y == 36:
                    col = orange[4] if rel in (1, 2) else (orange[3] if rel <= 5 else orange[1])
                else:
                    col = orange[2] if rel <= 2 else orange[1]
            else:
                if rel == 0:
                    col = orange[4] if y < 25 else orange[3]
                elif rel == 1:
                    col = orange[5] if (15 <= y <= 19) else (orange[4] if (y % 7 in (2, 3)) else orange[3])
                elif rel in (2, 3):
                    col = orange[3] if ((x + y) % 6 in (0, 1, 2)) else orange[2]
                elif rel == 4:
                    col = orange[2]
                else:
                    col = orange[1]
        put(img, x, y, col)

    # Extra pulled-candy crease details over the arch
    hline(img, 13, 18, 10, orange[3])
    hline(img, 14, 17, 11, orange[2])
    put(img, 10, 9, orange[5])
    put(img, 11, 9, orange[5])
    put(img, 9, 10, orange[5])

    # 6. Blunt wooden hook protruding forward from under the candy arch (x = 13..18, y = 11..17)
    hline(img, 14, 17, 11, wood[0])
    for y in range(12, 17):
        put(img, 13, y, wood[0])
        put(img, 18, y, wood[0])
    hline(img, 14, 17, 17, wood[0])

    # Top plane of blunt hook (y = 12..13)
    hline(img, 14, 15, 12, wood[5])
    hline(img, 16, 17, 12, wood[4])
    hline(img, 14, 16, 13, wood[6])
    put(img, 17, 13, wood[5])

    # Blunt rounded front face of hook (y = 14..16)
    hline(img, 14, 15, 14, wood[5])
    put(img, 16, 14, wood[4])
    put(img, 17, 14, wood[3])

    hline(img, 14, 15, 15, wood[4])
    put(img, 16, 15, wood[3])
    put(img, 17, 15, wood[2])

    put(img, 14, 16, wood[3])
    hline(img, 15, 16, 16, wood[2])
    put(img, 17, 16, wood[1])

    return img


def draw_dune_seated_drummer():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under square plinth
    hline(img, 3, 29, 30, ink[0])
    put(img, 2, 30, ink[1])
    put(img, 30, 30, ink[1])
    put(img, 30, 28, ink[1])
    put(img, 30, 29, ink[0])
    hline(img, 6, 27, 31, ink[1])

    # 2. Square plinth in 3/4 top-down view (x = 2..29, y = 18..29)
    # Top plane (y = 18..24)
    hline(img, 6, 25, 18, soil[0])

    put(img, 5, 19, soil[0])
    hline(img, 6, 16, 19, soil[5])
    hline(img, 17, 25, 19, soil[4])
    put(img, 26, 19, soil[0])

    put(img, 4, 20, soil[0])
    hline(img, 5, 16, 20, soil[4])
    hline(img, 17, 26, 20, soil[3])
    put(img, 27, 20, soil[0])

    for y in range(21, 24):
        put(img, 3, y, soil[0])
        put(img, 4, y, soil[5])
        hline(img, 5, 16, y, soil[4])
        hline(img, 17, 24, y, soil[3])
        hline(img, 25, 27, y, soil[2])
        put(img, 28, y, soil[0])

    # Cast shadow of cross-legged figure on plinth top plane
    hline(img, 6, 26, 22, soil[2])
    hline(img, 7, 27, 23, soil[1])
    hline(img, 24, 27, 21, soil[2])

    # Front lip of plinth top plane (y = 24)
    put(img, 3, 24, soil[0])
    hline(img, 4, 15, 24, soil[5])
    hline(img, 16, 23, 24, soil[4])
    hline(img, 24, 27, 24, soil[3])
    put(img, 28, 24, soil[0])

    # Molded front face of square plinth (y = 25..29)
    for y in (25, 26):
        put(img, 3, y, soil[0])
        hline(img, 4, 12, y, soil[3])
        hline(img, 13, 21, y, soil[2])
        hline(img, 22, 27, y, soil[1])
        put(img, 28, y, soil[0])
    # Stone masonry block joints & weathered highlight
    vline(img, 10, 25, 26, soil[1])
    put(img, 11, 25, soil[4])
    vline(img, 21, 25, 26, soil[1])

    # Stepped lower base molding (y = 27..29)
    put(img, 2, 27, soil[0])
    hline(img, 3, 14, 27, soil[4])
    hline(img, 15, 23, 27, soil[3])
    hline(img, 24, 28, 27, soil[2])
    put(img, 29, 27, soil[0])

    put(img, 2, 28, soil[0])
    hline(img, 3, 11, 28, soil[3])
    hline(img, 12, 21, 28, soil[2])
    hline(img, 22, 28, 28, soil[1])
    put(img, 29, 28, soil[0])

    hline(img, 2, 29, 29, soil[0])

    # 3. Cross-legged sandstone drummer body & sloped shoulders (cedar ramp)
    body = set()
    row_spans = {
        8: (12, 19),
        9: (10, 21),
        10: (8, 23),
        11: (7, 24),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (7, 24),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (8, 23),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            body.add((x, y))

    for (ox, oy) in outline_4conn(body, w, h):
        put(img, ox, oy, cedar[0])

    for (x, y) in sorted(body):
        if y <= 14:
            # Sloped shoulders, upper arms & carved sandstone torso
            if x <= 11:
                if y <= 11 and x <= 10:
                    col = cedar[6]
                elif y <= 13:
                    col = cedar[5]
                else:
                    col = cedar[4]
            elif x <= 19:
                if y <= 10:
                    col = cedar[2] if 13 <= x <= 18 else cedar[4]
                else:
                    col = cedar[4] if x <= 15 else cedar[3]
            else:
                if y <= 10 and x <= 22:
                    col = cedar[4]
                elif x <= 22:
                    col = cedar[3]
                else:
                    col = cedar[2] if y <= 12 else cedar[1]
        elif y <= 16:
            # Waist / mid-torso behind drum
            col = cedar[4] if x <= 11 else (cedar[3] if x <= 19 else cedar[2])
        else:
            # Crossed legs & rounded knees sitting on plinth
            if x <= 12:
                # Left bent knee & front shin
                if y in (18, 19) and 6 <= x <= 10:
                    col = cedar[6] if (y == 18 and x <= 8) else cedar[5]
                elif y <= 20:
                    col = cedar[4]
                elif y == 21:
                    col = cedar[3] if x >= 8 else cedar[2]
                else:
                    col = cedar[2]
            elif x >= 20:
                # Right bent knee (shaded right side)
                if y == 18 and 21 <= x <= 24:
                    col = cedar[4]
                elif y <= 20 and x <= 23:
                    col = cedar[3]
                elif y <= 20:
                    col = cedar[2]
                else:
                    col = cedar[1]
            else:
                # Overlapping crossed ankles/shins in front center
                if y == 20:
                    col = cedar[4] if x <= 16 else cedar[3]
                elif y == 21:
                    col = cedar[4] if 12 <= x <= 17 else cedar[2]
                else:
                    col = cedar[2] if x <= 17 else cedar[1]
        put(img, x, y, col)

    # Carved robe V-fold on chest & cross-legged overlap crease
    put(img, 12, 11, cedar[2])
    put(img, 13, 12, cedar[2])
    put(img, 19, 11, cedar[2])
    put(img, 18, 12, cedar[2])
    # Diagonal shin overlap crease showing crossed legs
    put(img, 20, 20, cedar[1])
    put(img, 18, 21, cedar[1])
    put(img, 19, 21, cedar[1])
    put(img, 15, 21, cedar[5])
    put(img, 16, 21, cedar[5])
    put(img, 13, 22, cedar[1])
    put(img, 14, 22, cedar[1])

    # 4. Broad drum tilted across the lap (higher on left, tilted down-right)
    # Drum shell / resonant body (cha ramp)
    shell = set()
    shell_rows = {
        15: (9, 22),
        16: (9, 23),
        17: (10, 23),
        18: (11, 22),
        19: (13, 21),
        20: (15, 19),
    }
    for y, (x0, x1) in shell_rows.items():
        for x in range(x0, x1 + 1):
            shell.add((x, y))

    for (ox, oy) in outline_4conn(shell, w, h):
        put(img, ox, oy, cha[0])

    for (x, y) in sorted(shell):
        if x <= 12:
            col = cha[5] if y <= 17 else cha[4]
        elif x <= 17:
            col = cha[4] if ((x + y) % 2 == 0) else cha[3]
        elif x <= 20:
            col = cha[3] if ((x + y) % 2 == 0) else cha[2]
        else:
            col = cha[1]
        put(img, x, y, col)

    # Carved rope-lacing diagonal highlights on drum shell
    for lx, ly in ((11, 17), (13, 18), (15, 18), (17, 19), (19, 18)):
        if (lx, ly) in shell:
            put(img, lx, ly, cha[6] if lx <= 15 else cha[4])

    # Broad tilted elliptical drumhead facing 3/4 top-left/up (cream ramp)
    head_plane = set()
    cx, cy = 15.6, 15.0
    ang = math.radians(-13.0)
    cos_a, sin_a = math.cos(ang), math.sin(ang)
    for y in range(12, 19):
        for x in range(8, 24):
            dx = x - cx
            dy = y - cy
            rx = dx * cos_a - dy * sin_a
            ry = dx * sin_a + dy * cos_a
            if (rx / 6.6) ** 2 + (ry / 2.25) ** 2 <= 1.0:
                head_plane.add((x, y))

    for (ox, oy) in outline_4conn(head_plane, w, h):
        put(img, ox, oy, cream[0])

    for (x, y) in sorted(head_plane):
        if x <= 13 and y <= 15:
            col = cream[5]
        elif x <= 17 and y <= 15:
            col = cream[4]
        elif x <= 19 and y <= 16:
            col = cream[3]
        else:
            col = cream[2]
        put(img, x, y, col)
    # Subtle inner drumhead tone spot & top-left rim gleam
    put(img, 11, 13, cream[6])
    put(img, 12, 13, cream[6])
    put(img, 15, 15, cream[3])
    put(img, 16, 15, cream[2])

    # 5. Carved sandstone hands curving from arms onto the tilted drumhead
    # Left hand striking left side of drum
    for hx, hy, c in (
        (8, 13, cedar[5]),
        (9, 13, cedar[6]),
        (10, 14, cedar[6]),
        (11, 14, cedar[5]),
        (10, 15, cedar[3]),
        (11, 15, cream[1]),
    ):
        put(img, hx, hy, c)

    # Right hand poised over center-right of drumhead
    for hx, hy, c in (
        (22, 14, cedar[3]),
        (21, 14, cedar[4]),
        (20, 15, cedar[4]),
        (19, 15, cedar[5]),
        (18, 15, cedar[4]),
        (18, 16, cream[1]),
        (19, 16, cream[1]),
        (20, 16, cream[1]),
    ):
        put(img, hx, hy, c)

    # 6. Head & bulbous wrapped turban above the sloped shoulders (cedar ramp)
    # Carved sandstone face & beard (x = 11..20, y = 6..10)
    for y in range(6, 10):
        put(img, 11, y, cedar[0])
        put(img, 20, y, cedar[0])
    hline(img, 13, 18, 10, cedar[1])
    put(img, 12, 9, cedar[1])
    put(img, 19, 9, cedar[0])

    # Brow in shadow under turban
    hline(img, 12, 16, 6, cedar[2])
    hline(img, 17, 19, 6, cedar[1])
    # Eyes, nose bridge, cheeks & beard
    put(img, 12, 7, cedar[4])
    put(img, 13, 7, cedar[1])
    put(img, 14, 7, cedar[3])
    put(img, 15, 7, cedar[5])
    put(img, 16, 7, cedar[4])
    put(img, 17, 7, cedar[1])
    put(img, 18, 7, cedar[2])
    put(img, 19, 7, cedar[2])

    put(img, 12, 8, cedar[4])
    put(img, 13, 8, cedar[4])
    put(img, 14, 8, cedar[4])
    put(img, 15, 8, cedar[5])
    put(img, 16, 8, cedar[3])
    put(img, 17, 8, cedar[3])
    put(img, 18, 8, cedar[2])
    put(img, 19, 8, cedar[1])

    hline(img, 13, 15, 9, cedar[3])
    hline(img, 16, 18, 9, cedar[2])

    # Bulbous wrapped sandstone turban (x = 9..22, y = 1..6)
    turban = set()
    turban_rows = {
        2: (12, 19),
        3: (10, 21),
        4: (10, 21),
        5: (10, 21),
        6: (11, 20),
    }
    for y, (x0, x1) in turban_rows.items():
        for x in range(x0, x1 + 1):
            turban.add((x, y))

    for (ox, oy) in outline_4conn(turban, w, h):
        if oy <= 6:
            put(img, ox, oy, cedar[0])

    for (x, y) in sorted(turban):
        if y == 2:
            col = cedar[6] if x <= 16 else cedar[5]
        elif y == 3:
            col = cedar[6] if x <= 14 else (cedar[5] if x <= 18 else cedar[4])
        elif y == 4:
            col = cedar[5] if x <= 15 else (cedar[4] if x <= 19 else cedar[3])
        elif y == 5:
            col = cedar[4] if x <= 14 else (cedar[3] if x <= 18 else cedar[2])
        else:
            col = cedar[3] if x <= 14 else (cedar[2] if x <= 18 else cedar[1])
        put(img, x, y, col)

    # Diagonal overlapping cloth-wrap creases & central knot on turban
    for tx, ty, tc in (
        (12, 3, cedar[4]),
        (13, 4, cedar[3]),
        (14, 5, cedar[2]),
        (19, 3, cedar[3]),
        (18, 4, cedar[2]),
        (17, 5, cedar[2]),
        (15, 4, cedar[6]),
        (16, 4, cedar[5]),
        (15, 5, cedar[5]),
    ):
        put(img, tx, ty, tc)

    return img


def draw_brittle_slab(img, a, b, c, thickness, seed_coords, cast_on_board_only=False):
    w, h = img.size
    orange = PAL["orange"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]

    top_set = set()
    for y in range(h):
        for x in range(w):
            if point_in_triangle(x, y, a, b, c):
                top_set.add((x, y))

    body_set = set(top_set)
    for (x, y) in top_set:
        for dy in range(1, thickness + 1):
            if y + dy < h:
                body_set.add((x, y + dy))

    front_set = body_set - top_set
    out_set = outline_4conn(body_set, w, h)
    full_set = body_set | out_set

    # Subtle 1px drop shadow onto dark palm board or lower brittle slabs
    for (x, y) in full_set:
        sx, sy = x + 1, y + 1
        if 0 <= sx < w and 0 <= sy < h and (sx, sy) not in full_set:
            cur = img.getpixel((sx, sy))
            if cur[3] == 255:
                if cur in darkwood and cur != darkwood[0]:
                    put(img, sx, sy, darkwood[1])
                elif not cast_on_board_only and cur in orange and cur != orange[0]:
                    put(img, sx, sy, orange[1])

    # Outline in darkest amber shade orange[0]
    for (ox, oy) in out_set:
        put(img, ox, oy, orange[0])

    # Centroid & lowest vertex to split front-left vs front-right thickness facets
    cx = (a[0] + b[0] + c[0]) / 3.0
    cy = (a[1] + b[1] + c[1]) / 3.0
    low_v = max((a, b, c), key=lambda p: (p[1], p[0]))

    # Shade top plane (glossy amber gradient from top-left to bottom-right)
    for (x, y) in sorted(top_set):
        light_val = (cx - x) * 0.7 + (cy - y) * 1.1
        has_top_left_edge = ((x - 1, y) not in top_set) or ((x, y - 1) not in top_set)
        if has_top_left_edge and (x <= cx + 2 or y <= cy):
            col = orange[5] if (x + y) % 4 != 0 else orange[4]
        elif light_val >= 1.6:
            col = orange[4]
        elif light_val >= -1.4:
            col = orange[3]
        else:
            col = orange[2]
        put(img, x, y, col)

    # Front lip catchlight where top plane meets thick front cliff
    for (x, y) in top_set:
        if (x, y + 1) in front_set and x <= low_v[0] + 1:
            put(img, x, y, orange[4] if x <= low_v[0] - 1 else orange[3])

    # Shade thick 2px vertical front faces
    for (x, y) in sorted(front_set):
        is_upper_row = (x, y - 1) in top_set
        if x <= low_v[0]:
            col = orange[3] if is_upper_row else orange[2]
        else:
            col = orange[2] if is_upper_row else orange[1]
        put(img, x, y, col)

    # Pale toasted sesame seed flecks across the top plane
    for idx, (sx, sy) in enumerate(seed_coords):
        if (sx, sy) in top_set:
            if sx <= cx + 1:
                scol = cream[6] if idx % 2 == 0 else cream[5]
            else:
                scol = cream[5] if idx % 2 == 0 else cream[4]
            put(img, sx, sy, scol)


def draw_sesame_slab_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]

    # 1. Opaque ground contact shadow under the dark palm board
    hline(img, 4, 29, 15, ink[0])
    put(img, 3, 15, ink[1])
    put(img, 30, 15, ink[1])
    put(img, 29, 14, ink[0])
    put(img, 30, 13, ink[0])
    put(img, 30, 14, ink[1])

    # 2. Dark palm board in 3/4 top-down view (x = 1..30, y = 4..14)
    # Back outline
    hline(img, 4, 27, 4, darkwood[0])

    # Visible top plane (y = 5..11) with fibrous dark palm-wood grain
    put(img, 3, 5, darkwood[0])
    hline(img, 4, 15, 5, darkwood[5])
    hline(img, 16, 23, 5, darkwood[4])
    hline(img, 24, 27, 5, darkwood[3])
    put(img, 28, 5, darkwood[0])

    for y in (6, 7):
        put(img, 2, y, darkwood[0])
        put(img, 3, y, darkwood[5])
        hline(img, 4, 21, y, darkwood[3])
        hline(img, 22, 28, y, darkwood[2])
        put(img, 29, y, darkwood[0])

    for y in range(8, 11):
        put(img, 1, y, darkwood[0])
        put(img, 2, y, darkwood[4])
        hline(img, 3, 20, y, darkwood[3])
        hline(img, 21, 29, y, darkwood[2])
        put(img, 30, y, darkwood[0])

    # Fibrous palm vascular streaks on exposed top plane
    for gx0, gx1, gy, gcol in (
        (4, 7, 6, darkwood[4]),
        (24, 27, 6, darkwood[3]),
        (3, 5, 8, darkwood[5]),
        (25, 28, 8, darkwood[4]),
        (3, 7, 10, darkwood[4]),
        (18, 22, 10, darkwood[4]),
        (24, 28, 10, darkwood[1]),
    ):
        hline(img, gx0, gx1, gy, gcol)

    # Front rim of board top surface (y = 11)
    put(img, 1, 11, darkwood[0])
    hline(img, 2, 16, 11, darkwood[4])
    hline(img, 17, 24, 11, darkwood[3])
    hline(img, 25, 29, 11, darkwood[2])
    put(img, 30, 11, darkwood[0])

    # Thick front face of dark palm board (y = 12..14)
    put(img, 1, 12, darkwood[0])
    hline(img, 2, 10, 12, darkwood[3])
    hline(img, 11, 19, 12, darkwood[2])
    hline(img, 20, 29, 12, darkwood[1])
    put(img, 30, 12, darkwood[0])

    put(img, 2, 13, darkwood[0])
    hline(img, 3, 13, 13, darkwood[2])
    hline(img, 14, 28, 13, darkwood[1])
    put(img, 29, 13, darkwood[0])

    hline(img, 3, 28, 14, darkwood[0])

    # 3. Three overlapping thick amber sesame brittle triangles with offset points & pale seed flecks
    # Bottom-left brittle triangle
    draw_brittle_slab(
        img,
        a=(2.6, 6.4),
        b=(8.4, 1.6),
        c=(14.6, 9.2),
        thickness=2,
        seed_coords=[(8, 3), (6, 5), (9, 5), (5, 6), (8, 7), (11, 7)],
        cast_on_board_only=True,
    )

    # Middle-right brittle triangle
    draw_brittle_slab(
        img,
        a=(15.4, 8.8),
        b=(23.2, 1.6),
        c=(28.6, 6.4),
        thickness=2,
        seed_coords=[(23, 3), (21, 5), (25, 5), (19, 6), (23, 6), (26, 6), (18, 7)],
        cast_on_board_only=False,
    )

    # Top-center overlapping brittle triangle
    draw_brittle_slab(
        img,
        a=(10.4, 2.2),
        b=(20.8, 3.6),
        c=(15.2, 8.6),
        thickness=2,
        seed_coords=[(12, 3), (15, 3), (18, 4), (13, 5), (16, 5), (15, 7)],
        cast_on_board_only=False,
    )

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-date-palm-sugar-paddle", (32, 48), draw_date_palm_sugar_paddle()),
        ("fa-dune-seated-drummer", (32, 32), draw_dune_seated_drummer()),
        ("fa-sesame-slab-stack", (32, 16), draw_sesame_slab_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()