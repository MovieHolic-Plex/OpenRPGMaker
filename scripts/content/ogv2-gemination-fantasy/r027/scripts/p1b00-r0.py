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
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def draw_split_log_fire():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    brick = PAL["brick"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # Soft ground contact shadow
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 28.2) / 2.4
            d2 = nx * nx + ny * ny
            if d2 <= 0.55:
                put(img, x, y, kuro[0])
            elif d2 <= 1.0:
                put(img, x, y, asphalt[0])

    # Top ellipse horizontal bounds (y=9..16, width 20, height 8 -> ~38% top plane)
    top_spans = {
        9: (11, 20),
        10: (9, 22),
        11: (7, 24),
        12: (6, 25),
        13: (6, 25),
        14: (7, 24),
        15: (9, 22),
        16: (11, 20),
    }

    # Bottom profile per x matching top ellipse curvature
    bot_y = {}
    for x in range(6, 26):
        dx = abs(x - 15.5)
        if dx < 5.0:
            bot_y[x] = 29
        elif dx < 7.0:
            bot_y[x] = 28
        elif dx < 9.0:
            bot_y[x] = 27
        else:
            bot_y[x] = 26

    # Front y of top ellipse for each x
    front_top_y = {}
    for x in range(6, 26):
        front_top_y[x] = max(y for y, (x1, x2) in top_spans.items() if x1 <= x <= x2)

    # Bark cylinder body
    col_base = {
        7: wood[2],
        8: wood[3],
        9: wood[4],
        10: wood[5],
        11: wood[4],
        12: wood[4],
        13: wood[3],
        14: wood[3],
        15: wood[3],
        16: wood[2],
        17: wood[2],
        18: wood[2],
        19: wood[2],
        20: wood[2],
        21: wood[1],
        22: wood[1],
        23: dwood[1],
        24: dwood[1],
    }

    for x in range(6, 26):
        y_start = front_top_y[x] + 1
        y_end = bot_y[x]
        for y in range(y_start, y_end + 1):
            if x == 6:
                put(img, x, y, wood[0])
            elif x == 25:
                put(img, x, y, dwood[0])
            elif y == y_end:
                put(img, x, y, wood[0] if x < 15 else dwood[0])
            else:
                c = col_base[x]
                # Bark vertical ridges, knots, and crevices
                if x == 10 and y >= 24:
                    c = wood[4]
                elif x == 10 and 17 <= y <= 19:
                    c = wood[6]
                elif x == 12 and 17 <= y <= 20:
                    c = wood[5]
                elif x == 8 and 19 <= y <= 24:
                    c = wood[2]
                elif x == 11 and 20 <= y <= 25:
                    c = wood[2]
                elif x == 18 and 18 <= y <= 22:
                    c = wood[3]
                elif x == 19 and 20 <= y <= 26:
                    c = wood[1]
                elif x == 22 and 18 <= y <= 24:
                    c = wood[0]
                elif x == 24 and y >= 22:
                    c = wood[0]
                put(img, x, y, c)

    # Cut top plane (bark rim + pale cut wood + growth ring + center scorch)
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            is_rim = (
                y == 9
                or y == 16
                or x == x1
                or x == x2
                or (y in (10, 15) and (x <= x1 + 1 or x >= x2 - 1))
            )
            if is_rim:
                if y <= 12 and x <= 16:
                    put(img, x, y, wood[2])
                elif x <= 14:
                    put(img, x, y, wood[1])
                else:
                    put(img, x, y, wood[0] if y <= 13 else dwood[0])
            else:
                nx = (x - 15.5) / 8.5
                ny = (y - 12.5) / 3.2
                r = math.sqrt(nx * nx + ny * ny)
                if r < 0.36:
                    c = dwood[2]
                elif r < 0.52:
                    c = cedar[2]
                elif 0.64 <= r <= 0.78:
                    c = cream[2] if (x + y > 28) else cedar[4]
                else:
                    if x + y <= 25:
                        c = cream[5]
                    elif x + y <= 29:
                        c = cream[4]
                    else:
                        c = cream[3]
                put(img, x, y, c)

    # Black cross-shaped split across the cut top (slightly angled 3/4 '+' so all 4 arms show clearly)
    # Left-to-right cross split
    for x in range(6, 13):
        put(img, x, 11 if x <= 9 else 12, kuro[0])
        put(img, x, 12 if x <= 9 else 13, dwood[0])
    for x in range(18, 26):
        put(img, x, 12 if x <= 21 else 13, kuro[0])
        put(img, x, 13 if x <= 21 else 14, dwood[0])
    # Warm char edge hints near center of horizontal split
    put(img, 12, 12, orange[1])
    put(img, 18, 13, orange[1])

    # Back-to-front cross split across cut top
    # Rear arm (visible to upper-right of center flame base)
    for y in (9, 10):
        put(img, 17, y, kuro[0])
        put(img, 18, y, dwood[0])
    put(img, 16, 11, kuro[0])
    put(img, 17, 11, dwood[0])
    # Front arm leading into front bark seam
    for y in (14, 15, 16):
        put(img, 14, y, kuro[0])
        put(img, 15, y, dwood[0])
    put(img, 14, 15, orange[2])
    put(img, 15, 16, orange[3])

    # Glowing seam down the bark front (x=14..15, y=17..27) + warm bounce light on bark edges
    seam_rows = {
        17: (orange[1], yellow[4], orange[4], orange[2]),
        18: (dwood[0], orange[4], yellow[3], brick[3]),
        19: (brick[3], yellow[4], orange[3], dwood[0]),
        20: (orange[1], orange[4], orange[3], orange[1]),
        21: (dwood[0], orange[3], orange[2], brick[3]),
        22: (brick[2], orange[3], red[3], dwood[0]),
        23: (dwood[0], orange[2], red[3], brick[2]),
        24: (brick[2], red[3], orange[2], dwood[0]),
        25: (dwood[0], red[2], orange[1], wood[1]),
        26: (wood[2], dwood[0], red[1], wood[1]),
        27: (wood[2], dwood[0], dwood[0], wood[1]),
    }
    for y, (c13, c14, c15, c16) in seam_rows.items():
        put(img, 13, y, c13)
        put(img, 14, y, c14)
        put(img, 15, y, c15)
        put(img, 16, y, c16)

    # Single amber flame rising from the center of the cross split
    flame_pixels = {
        1: [(16, orange[1])],
        2: [(15, orange[1]), (16, orange[3])],
        3: [(15, orange[1]), (16, orange[4]), (17, orange[1])],
        4: [(14, orange[1]), (15, orange[3]), (16, yellow[4]), (17, orange[2])],
        5: [(13, orange[0]), (14, orange[3]), (15, orange[4]), (16, yellow[4]), (17, orange[2]), (18, orange[0])],
        6: [(13, orange[0]), (14, orange[3]), (15, yellow[4]), (16, yellow[5]), (17, orange[3]), (18, orange[1])],
        7: [(12, orange[0]), (13, orange[2]), (14, orange[4]), (15, yellow[5]), (16, orange[4]), (17, orange[2])],
        8: [(12, orange[0]), (13, orange[3]), (14, yellow[4]), (15, yellow[5]), (16, orange[3]), (17, orange[1])],
        9: [(12, orange[0]), (13, orange[3]), (14, yellow[4]), (15, yellow[5]), (16, orange[2])],
        10: [(12, orange[1]), (13, orange[3]), (14, yellow[5]), (15, yellow[5]), (16, orange[3])],
        11: [(13, orange[1]), (14, orange[4]), (15, yellow[5]), (16, yellow[4]), (17, orange[2])],
        12: [(13, red[3]), (14, orange[4]), (15, yellow[5]), (16, yellow[4]), (17, orange[2])],
        13: [(14, orange[3]), (15, yellow[4]), (16, orange[3])],
    }
    for y, row in flame_pixels.items():
        for x, col in row:
            put(img, x, y, col)

    return img


def draw_foldout_pantry():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # Ground contact shadows under feet, central carcass, and swung-out side wings
    hline(img, 3, 10, 28, asphalt[0])
    hline(img, 4, 9, 29, asphalt[0])
    hline(img, 36, 43, 28, asphalt[0])
    hline(img, 37, 42, 29, asphalt[0])
    fill_rect(img, 12, 29, 34, 30, asphalt[0])
    hline(img, 11, 35, 30, asphalt[0])
    hline(img, 13, 15, 31, asphalt[0])
    hline(img, 31, 33, 31, asphalt[0])
    # Darker direct contact pockets under all 4 feet
    hline(img, 17, 20, 29, kuro[0])
    hline(img, 26, 29, 29, kuro[0])
    hline(img, 12, 15, 30, kuro[0])
    hline(img, 31, 34, 30, kuro[0])

    # Four block feet (2 rear inset shaded feet + 2 front corner pine block feet)
    # Rear-left block foot (x=17..20, y=27..28)
    fill_rect(img, 17, 27, 20, 28, cedar[0])
    put(img, 18, 27, cedar[2])
    put(img, 19, 27, cedar[1])
    # Rear-right block foot (x=26..29, y=27..28)
    fill_rect(img, 26, 27, 29, 28, cedar[0])
    put(img, 27, 27, cedar[1])
    put(img, 28, 27, wood[2])
    # Front-left block foot (x=12..15, y=27..30)
    fill_rect(img, 12, 27, 15, 30, cedar[0])
    vline(img, 13, 27, 29, cedar[4])
    vline(img, 14, 27, 29, cedar[3])
    put(img, 13, 27, cedar[5])
    # Front-right block foot (x=31..34, y=27..30)
    fill_rect(img, 31, 27, 34, 30, cedar[0])
    vline(img, 32, 27, 29, cedar[3])
    vline(img, 33, 27, 29, cedar[2])

    # Central pine cabinet top plane (x=12..34, y=3..10, 8px tall -> ~33% of cabinet box)
    hline(img, 13, 33, 3, cedar[0])
    vline(img, 12, 4, 10, cedar[0])
    vline(img, 34, 4, 10, cedar[0])
    for y in range(4, 9):
        for x in range(13, 34):
            if y == 6:
                c = cedar[3]
            elif y == 8:
                c = cedar[6] if x <= 25 else cedar[5]
            else:
                c = cedar[5] if x <= 24 else cedar[4]
                if (y == 4 and 14 <= x <= 18) or (y == 7 and 15 <= x <= 21):
                    c = cedar[6]
            put(img, x, y, c)
    # Front edge thickness of top board
    for x in range(13, 34):
        put(img, x, 9, cedar[4] if x <= 25 else cedar[3])
    hline(img, 12, 34, 10, cedar[0])

    # Central cabinet frame walls, shelves, and recessed pine backboards (x=12..34, y=11..26)
    vline(img, 12, 11, 26, cedar[0])
    vline(img, 13, 11, 20, cedar[4])
    vline(img, 13, 21, 25, cedar[3])
    vline(img, 33, 11, 18, cedar[3])
    vline(img, 33, 19, 25, cedar[2])
    vline(img, 34, 11, 26, cedar[0])
    # Bottom pine board & outline
    for x in range(13, 34):
        put(img, x, 25, cedar[4] if x <= 24 else cedar[3])
    hline(img, 12, 34, 26, cedar[0])

    # Recessed interior cavities
    fill_rect(img, 14, 11, 32, 16, cedar[1])
    hline(img, 14, 32, 11, wood[0])
    vline(img, 14, 12, 16, wood[1])
    vline(img, 15, 12, 16, wood[2])
    hline(img, 16, 32, 14, wood[2])

    # Middle horizontal pine shelf (y=17..18)
    for x in range(14, 33):
        put(img, x, 17, cedar[5] if x <= 23 else cedar[4])
        put(img, x, 18, cedar[0])

    # Lower cavity backboard (y=19..24)
    fill_rect(img, 14, 19, 32, 24, wood[1])
    hline(img, 14, 32, 19, wood[0])
    vline(img, 14, 19, 24, wood[0])

    # Cream bread loaf on upper shelf (x=17..29, y=11..16)
    hline(img, 19, 27, 11, cream[0])
    put(img, 18, 12, cream[0])
    put(img, 28, 12, cream[0])
    row12 = [cream[5], cream[6], cream[2], cream[6], cream[5], cream[6], cream[2], cream[5], cream[4]]
    for i, c in enumerate(row12):
        put(img, 19 + i, 12, c)
    put(img, 17, 13, cream[0])
    put(img, 29, 13, cream[0])
    row13 = [cream[5], cream[6], cream[5], cream[2], cream[6], cream[5], cream[4], cream[2], cream[4], cream[3], cream[3]]
    for i, c in enumerate(row13):
        put(img, 18 + i, 13, c)
    put(img, 17, 14, cream[0])
    put(img, 29, 14, cream[0])
    for x in range(18, 29):
        if x <= 22:
            put(img, x, 14, cream[5])
        elif x <= 26:
            put(img, x, 14, cream[4])
        else:
            put(img, x, 14, cream[3])
    put(img, 18, 15, cream[0])
    put(img, 28, 15, cream[0])
    for x in range(19, 28):
        if x <= 22:
            put(img, x, 15, cream[4])
        elif x <= 25:
            put(img, x, 15, cream[3])
        else:
            put(img, x, 15, cream[2])
    hline(img, 18, 28, 16, cream[0])

    # Three blue crock fronts on lower shelf (x=15..19, 21..25, 27..31, y=19..24)
    crock_pattern = [
        [blue[0], blue[4], blue[5], blue[3], blue[0]],  # y=19 rolled rim
        [blue[0], blue[2], blue[3], blue[1], blue[0]],  # y=20 neck groove
        [blue[0], blue[5], blue[4], blue[3], blue[0]],  # y=21 glazed shoulder
        [blue[0], blue[4], blue[3], blue[2], blue[0]],  # y=22 stoneware belly
        [blue[0], blue[3], blue[2], blue[1], blue[0]],  # y=23 lower body
        [None, blue[0], blue[0], blue[0], None],        # y=24 rounded crock base
    ]
    for x0 in (15, 21, 27):
        for dy, prow in enumerate(crock_pattern):
            for dx, col in enumerate(prow):
                if col is not None:
                    put(img, x0 + dx, 19 + dy, col)

    # Left deep side compartment swung outward (x=1..11, angled forward 1px toward outer left)
    for x in range(1, 12):
        s = 1 if x <= 6 else 0  # 1px forward step on outer half
        y_top = 4 + s
        y_top_bot = 10 + s
        y_bot = 26 + s

        # Top plane of deep compartment box (7px tall)
        if not (x == 1):
            put(img, x, y_top, cedar[0])
        for y in range(y_top + 1, y_top_bot):
            if x == 1:
                put(img, x, y, cedar[0])
            elif y == y_top_bot - 1:
                put(img, x, y, cedar[6] if x <= 8 else cedar[5])
            elif y == y_top + 3:
                put(img, x, y, cedar[3])
            else:
                put(img, x, y, cedar[5] if x <= 7 else cedar[4])
        put(img, x, y_top_bot, cedar[0])

        # Vertical compartment box face & recessed deep storage shelves
        for y in range(y_top_bot + 1, y_bot):
            if x == 1:
                put(img, x, y, cedar[0])
            elif x == 2:
                put(img, x, y, cedar[5] if y <= 19 else cedar[4])
            elif x == 11:
                put(img, x, y, cedar[3])
            elif y == y_bot - 1:
                put(img, x, y, cedar[4])
            elif y == 16 + s:
                put(img, x, y, cedar[4])
            elif y == 17 + s:
                put(img, x, y, cedar[2])
            elif y == 22 + s:
                put(img, x, y, cedar[4])
            elif y in (23 + s, 24 + s):
                put(img, x, y, cedar[3])
            elif x in (3, 4):
                # Visible inner left wall depth of the swung-out deep box
                put(img, x, y, cedar[3] if x == 3 else cedar[2])
            else:
                put(img, x, y, wood[1] if y in (y_top_bot + 1, 18 + s) else cedar[1])
        put(img, x, y_bot, cedar[0])

    # Right deep side compartment swung outward (x=35..45, angled forward 1px toward outer right)
    for x in range(35, 46):
        s = 1 if x >= 40 else 0
        y_top = 4 + s
        y_top_bot = 10 + s
        y_bot = 26 + s

        # Top plane of right deep compartment
        if not (x == 45):
            put(img, x, y_top, cedar[0])
        for y in range(y_top + 1, y_top_bot):
            if x == 45:
                put(img, x, y, cedar[0])
            elif y == y_top_bot - 1:
                put(img, x, y, cedar[5] if x <= 40 else cedar[4])
            elif y == y_top + 3:
                put(img, x, y, cedar[2])
            else:
                put(img, x, y, cedar[4] if x <= 40 else cedar[3])
        put(img, x, y_top_bot, cedar[0])

        # Vertical compartment box face & recessed deep storage shelves
        for y in range(y_top_bot + 1, y_bot):
            if x == 45:
                put(img, x, y, cedar[0])
            elif x == 44:
                put(img, x, y, cedar[2])
            elif x == 35:
                put(img, x, y, cedar[2])
            elif y == y_bot - 1:
                put(img, x, y, cedar[3])
            elif y == 16 + s:
                put(img, x, y, cedar[3])
            elif y == 17 + s:
                put(img, x, y, cedar[1])
            elif y == 22 + s:
                put(img, x, y, cedar[3])
            elif y in (23 + s, 24 + s):
                put(img, x, y, cedar[2])
            elif x in (42, 43):
                # Visible inner right wall depth (in shadow from top-left light)
                put(img, x, y, wood[1] if x == 42 else cedar[1])
            else:
                put(img, x, y, wood[1] if y in (y_top_bot + 1, 18 + s) else cedar[2])
        put(img, x, y_bot, cedar[0])

    # Metal hinges joining main pantry carcass to swung-out deep side compartments
    for hy in (13, 21):
        put(img, 11, hy, steel[2])
        put(img, 12, hy, steel[4])
        put(img, 11, hy + 1, steel[0])
        put(img, 12, hy + 1, steel[2])

        put(img, 34, hy, steel[3])
        put(img, 35, hy, steel[1])
        put(img, 34, hy + 1, steel[1])
        put(img, 35, hy + 1, steel[0])

    return img


def draw_sling_log_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    leather = PAL["floorwood"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # Soft ground contact shadow beneath flat bottom
    hline(img, 4, 27, 28, asphalt[0])
    hline(img, 5, 26, 29, asphalt[0])
    hline(img, 7, 24, 29, kuro[0])
    hline(img, 8, 23, 30, asphalt[0])

    # 3/4 Top plane of receding logs & leather side wings (y=9..15)
    # Left & right leather wings wrapping back around the load
    hline(img, 7, 11, 9, leather[0])
    hline(img, 20, 24, 9, leather[0])
    for y in range(10, 16):
        lx1 = 6 if y == 10 else (5 if y == 11 else 4)
        put(img, lx1, y, leather[0])
        for x in range(lx1 + 1, 10):
            put(img, x, y, leather[4] if x <= 7 else leather[3])
        put(img, 10, y, leather[0])

        rx2 = 25 if y == 10 else (26 if y == 11 else 27)
        put(img, 21, y, leather[0])
        for x in range(22, rx2):
            put(img, x, y, leather[3] if x <= 23 else leather[2])
        put(img, rx2, y, leather[0])

    # Lower logs' receding dark bark shoulders tucked inside leather wings (y=11..19)
    for y in range(11, 20):
        put(img, 8, y, wood[0])
        put(img, 9, y, wood[3])
        put(img, 10, y, wood[2])
        put(img, 11, y, wood[1])

        put(img, 20, y, wood[1])
        put(img, 21, y, wood[2])
        put(img, 22, y, wood[1])
        put(img, 23, y, wood[0])

    # Top-center split log's receding 3/4 top surface (y=9..13, x=11..20)
    # Left side shows flat pale split wood plane; right side shows dark curved bark
    hline(img, 12, 15, 9, cream[1])
    hline(img, 16, 19, 9, wood[0])
    for y in range(10, 14):
        put(img, 11, y, cream[1])
        put(img, 12, y, cream[5])
        put(img, 13, y, cream[4])
        put(img, 14, y, cream[3] if y == 11 else cream[5])
        put(img, 15, y, cream[4])
        put(img, 16, y, wood[3])
        put(img, 17, y, wood[2])
        put(img, 18, y, wood[2] if y <= 11 else wood[1])
        put(img, 19, y, wood[1])
        put(img, 20, y, wood[0])

    # Main chestnut leather cradle walls and flat bottom (y=12..28)
    for y in range(12, 26):
        # Left chestnut leather cradle wall & rolled front edge
        lx = 4 if y <= 24 else 5
        put(img, lx, y, leather[0])
        put(img, lx + 1, y, leather[4] if y <= 21 else leather[3])
        put(img, lx + 2, y, leather[5] if y % 2 == 0 and y <= 22 else leather[4])
        put(img, lx + 3, y, leather[0])

        # Right chestnut leather cradle wall & rolled front edge
        rx = 27 if y <= 24 else 26
        put(img, rx - 3, y, leather[0])
        put(img, rx - 2, y, leather[3] if y <= 20 else leather[2])
        put(img, rx - 1, y, leather[1])
        put(img, rx, y, leather[0])

    # Deep interior shadow behind the 3 split-log ends
    fill_rect(img, 8, 15, 23, 25, dwood[0])

    # Thick flat bottom leather pad (y=26..28)
    put(img, 5, 26, leather[0])
    put(img, 6, 26, leather[3])
    hline(img, 7, 16, 26, leather[3])
    hline(img, 17, 24, 26, leather[2])
    put(img, 25, 26, leather[1])
    put(img, 26, 26, leather[0])

    put(img, 6, 27, leather[0])
    for x in range(7, 25):
        if x % 3 == 1 and x <= 22:
            put(img, x, 27, leather[4])  # leather saddle-stitching detail
        else:
            put(img, x, 27, leather[3] if x <= 15 else leather[2])
    put(img, 25, 27, leather[0])
    # Strictly flat resting bottom line
    hline(img, 7, 24, 28, leather[0])

    # Two broad loop handles above the load (leaving open daylight holes at x=9..11 & x=20..22, y=5..8)
    # Left broad loop handle (x=5..14, y=2..12)
    hline(img, 7, 12, 2, leather[0])
    put(img, 6, 3, leather[0])
    hline(img, 7, 11, 3, leather[5])
    put(img, 12, 3, leather[4])
    put(img, 13, 3, leather[0])

    put(img, 5, 4, leather[0])
    hline(img, 6, 8, 4, leather[4])
    hline(img, 9, 11, 4, leather[0])  # inner arch top border
    hline(img, 12, 13, 4, leather[3])
    put(img, 14, 4, leather[0])

    # Left handle rear strap leg (x=12..14, y=5..8)
    for y in range(5, 9):
        put(img, 12, y, leather[0])
        put(img, 13, y, leather[2])
        put(img, 14, y, leather[0])

    # Left handle front broad strap leg overlapping upper-left front leather wall (x=5..8, y=5..12)
    for y in range(5, 12):
        put(img, 5, y, leather[0])
        put(img, 6, y, leather[4] if y <= 8 else leather[3])
        put(img, 7, y, leather[4] if y <= 9 else leather[3])
        put(img, 8, y, leather[0])
    put(img, 6, 11, yellow[4])  # brass strap rivet
    hline(img, 5, 8, 12, leather[0])

    # Right broad loop handle (x=17..26, y=2..12)
    hline(img, 19, 24, 2, leather[0])
    put(img, 18, 3, leather[0])
    hline(img, 19, 22, 3, leather[4])
    hline(img, 23, 24, 3, leather[3])
    put(img, 25, 3, leather[0])

    put(img, 17, 4, leather[0])
    hline(img, 18, 19, 4, leather[3])
    hline(img, 20, 22, 4, leather[0])  # inner arch top border
    hline(img, 23, 25, 4, leather[3])
    put(img, 26, 4, leather[0])

    # Right handle rear strap leg (x=17..19, y=5..8)
    for y in range(5, 9):
        put(img, 17, y, leather[0])
        put(img, 18, y, leather[2])
        put(img, 19, y, leather[0])

    # Right handle front broad strap leg (x=23..26, y=5..12)
    for y in range(5, 12):
        put(img, 23, y, leather[0])
        put(img, 24, y, leather[3] if y <= 8 else leather[2])
        put(img, 25, y, leather[3] if y <= 7 else leather[2])
        put(img, 26, y, leather[0])
    put(img, 25, 11, yellow[3])  # brass strap rivet
    hline(img, 23, 26, 12, leather[0])

    # Three pale split-log ends showing through the open front
    # 1) Bottom-left split-log end (x=8..15, y=20..26): curved dark bark bottom-left, flat split top & right
    bl_end = {
        20: [(8, wood[0]), (9, cream[1]), (10, cream[1]), (11, cream[1]), (12, cream[1]), (13, cream[1]), (14, cream[0])],
        21: [(8, wood[0]), (9, cream[6]), (10, cream[6]), (11, cream[5]), (12, cream[5]), (13, cream[4]), (14, cream[1])],
        22: [(8, wood[0]), (9, wood[2]), (10, cream[5]), (11, cream[5]), (12, cream[2]), (13, cream[4]), (14, cream[4]), (15, cream[1])],
        23: [(8, wood[0]), (9, wood[2]), (10, cream[5]), (11, cream[2]), (12, cream[4]), (13, cream[4]), (14, cream[3]), (15, cream[0])],
        24: [(8, wood[0]), (9, wood[1]), (10, cream[4]), (11, cream[4]), (12, cream[2]), (13, cream[3]), (14, cream[3]), (15, cream[0])],
        25: [(9, wood[0]), (10, wood[1]), (11, cream[3]), (12, cream[3]), (13, cream[2]), (14, cream[0])],
        26: [(10, wood[0]), (11, wood[0]), (12, wood[0]), (13, wood[0])],
    }
    for y, row in bl_end.items():
        for x, col in row:
            put(img, x, y, col)

    # 2) Bottom-right split-log end (x=16..23, y=20..26): flat split top & left, curved dark bark bottom-right
    br_end = {
        20: [(17, cream[0]), (18, cream[1]), (19, cream[1]), (20, cream[1]), (21, cream[1]), (22, wood[0])],
        21: [(17, cream[1]), (18, cream[6]), (19, cream[5]), (20, cream[5]), (21, cream[4]), (22, wood[2]), (23, wood[0])],
        22: [(16, cream[1]), (17, cream[5]), (18, cream[5]), (19, cream[2]), (20, cream[4]), (21, cream[3]), (22, wood[1]), (23, wood[0])],
        23: [(16, cream[0]), (17, cream[5]), (18, cream[4]), (19, cream[4]), (20, cream[2]), (21, cream[3]), (22, wood[1]), (23, wood[0])],
        24: [(16, cream[0]), (17, cream[4]), (18, cream[3]), (19, cream[3]), (20, cream[3]), (21, cream[2]), (22, wood[1]), (23, wood[0])],
        25: [(17, cream[0]), (18, cream[3]), (19, cream[2]), (20, cream[2]), (21, wood[1]), (22, wood[0])],
        26: [(18, wood[0]), (19, wood[0]), (20, wood[0]), (21, wood[0])],
    }
    for y, row in br_end.items():
        for x, col in row:
            put(img, x, y, col)

    # 3) Top-center split-log end (x=12..19, y=14..19): flat split left & bottom wedge, dark bark right arc
    tc_end = {
        14: [(12, cream[1]), (13, cream[6]), (14, cream[6]), (15, cream[5]), (16, wood[2]), (17, wood[1]), (18, wood[1]), (19, wood[0])],
        15: [(12, cream[1]), (13, cream[6]), (14, cream[5]), (15, cream[5]), (16, cream[4]), (17, cream[4]), (18, wood[2]), (19, wood[0])],
        16: [(12, cream[1]), (13, cream[5]), (14, cream[5]), (15, cream[2]), (16, cream[4]), (17, cream[3]), (18, wood[1]), (19, wood[0])],
        17: [(12, cream[0]), (13, cream[5]), (14, cream[4]), (15, cream[4]), (16, cream[2]), (17, cream[3]), (18, wood[1]), (19, wood[0])],
        18: [(12, cream[0]), (13, cream[4]), (14, cream[3]), (15, cream[3]), (16, cream[3]), (17, cream[2]), (18, cream[0])],
        19: [(13, cream[0]), (14, cream[0]), (15, cream[0]), (16, cream[0]), (17, cream[0]), (18, cream[0])],
    }
    for y, row in tc_end.items():
        for x, col in row:
            put(img, x, y, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-split-log-fire", (32, 32), draw_split_log_fire()),
        ("fa-camp-foldout-pantry", (48, 32), draw_foldout_pantry()),
        ("fa-camp-sling-log-carrier", (32, 32), draw_sling_log_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()