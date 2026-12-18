import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def put_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(px, x, y, color)


def vline(px, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(px, x, y, color)


def rect_fill(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(px, x, y, color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Disallowed RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_diver_suit_roll():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    glass = PAL["glass"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Opaque ground contact shadow under horizontal suit roll & upright helmet
    hline(px, 2, 19, 25, pavement[0])
    hline(px, 2, 19, 26, pavement[0])
    hline(px, 4, 18, 27, pavement[0])
    hline(px, 3, 18, 25, ink[0])
    hline(px, 4, 17, 26, ink[0])

    hline(px, 16, 29, 26, pavement[0])
    hline(px, 16, 30, 27, pavement[0])
    hline(px, 17, 29, 28, pavement[0])
    hline(px, 19, 27, 29, pavement[0])
    hline(px, 18, 28, 27, ink[0])
    hline(px, 19, 27, 28, ink[0])

    # 2. Rolled-up brown canvas diving suit lying horizontally (x=1..20, y=10..25)
    for x in range(5, 21):
        cinched = x in (8, 9, 15, 16) or x == 20
        y_top = 11 if cinched else 10
        y_bot = 24 if cinched else 25

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = cedar[0]
            elif y == y_bot:
                col = wood[0]
            else:
                rel = (y - y_top) / float(y_bot - y_top)
                if rel < 0.16:
                    col = cedar[6] if x in (6, 7, 10, 11, 12, 13) else cedar[5]
                elif rel < 0.34:
                    col = cedar[5] if x < 17 else cedar[4]
                elif rel < 0.52:
                    col = cedar[4] if x < 17 else cedar[3]
                elif rel < 0.72:
                    col = cedar[3] if x < 17 else cedar[2]
                elif rel < 0.86:
                    col = cedar[2] if x < 16 else cedar[1]
                else:
                    col = cedar[1] if x < 16 else wood[1]
            put_px(px, x, y, col)

    # Folded canvas flap crease & single tucked rubber wrist cuff edge along front fold
    for x in (6, 7, 10, 14, 17):
        put_px(px, x, 18, cedar[1])
        put_px(px, x, 19, cedar[3])
    # Dark vulcanized cuff edge tucked into the middle fold
    hline(px, 11, 13, 17, asphalt[0])
    put_px(px, 11, 18, asphalt[3])
    put_px(px, 12, 18, asphalt[4])
    put_px(px, 13, 18, asphalt[2])
    hline(px, 11, 13, 19, asphalt[0])

    # Subtle canvas pinch wrinkles beside the ropes
    put_px(px, 7, 13, cedar[4])
    put_px(px, 7, 15, cedar[2])
    put_px(px, 10, 14, cedar[5])
    put_px(px, 10, 16, cedar[2])
    put_px(px, 14, 13, cedar[4])
    put_px(px, 14, 15, cedar[2])
    put_px(px, 17, 14, cedar[2])

    # 3/4 elliptical left end-face of rolled suit showing spiral canvas layers (x=1..5)
    end_spans = {
        1: (14, 21),
        2: (12, 23),
        3: (11, 24),
        4: (10, 24),
        5: (10, 24),
    }
    for x, (yt, yb) in end_spans.items():
        for y in range(yt, yb + 1):
            if x == 1 or y == yt:
                put_px(px, x, y, cedar[0] if y < 19 else wood[0])
            elif y == yb:
                put_px(px, x, y, wood[0])
            elif x == 5:
                # Outer rolled lip separating end-face from cylinder top/front
                if y <= 13:
                    put_px(px, x, y, cedar[5])
                elif y <= 18:
                    put_px(px, x, y, cedar[4])
                elif y <= 21:
                    put_px(px, x, y, cedar[2])
                else:
                    put_px(px, x, y, cedar[1])
            else:
                if y <= 14:
                    put_px(px, x, y, cedar[4])
                elif y <= 18:
                    put_px(px, x, y, cedar[3])
                else:
                    put_px(px, x, y, cedar[2])

    # Spiral fold line inside the left rolled end
    spiral_dark = [
        (4, 13, cedar[0]),
        (3, 14, cedar[0]),
        (2, 16, cedar[0]),
        (2, 17, cedar[0]),
        (2, 18, wood[0]),
        (3, 20, wood[0]),
        (4, 19, cedar[0]),
        (4, 16, wood[0]),
        (4, 17, wood[0]),
        (3, 17, cedar[0]),
    ]
    for sx, sy, scol in spiral_dark:
        put_px(px, sx, sy, scol)
    put_px(px, 3, 15, cedar[4])
    put_px(px, 3, 16, cedar[3])
    put_px(px, 4, 15, cedar[3])
    put_px(px, 3, 22, cedar[1])
    put_px(px, 4, 22, cedar[1])
    put_px(px, 4, 23, cedar[1])

    # Two hemp rope bindings tied around the horizontal canvas roll (x=8..9 and x=15..16)
    for rx in (8, 15):
        put_px(px, rx, 10, straw[0])
        put_px(px, rx + 1, 10, straw[0])
        put_px(px, rx, 24, straw[0])
        put_px(px, rx + 1, 24, straw[0])
        for y in range(11, 24):
            if y <= 13:
                c0, c1 = cream[6], cream[4]
            elif y <= 17:
                if y % 2 == 0:
                    c0, c1 = cream[5], cream[3]
                else:
                    c0, c1 = cream[3], cream[5]
            elif y <= 20:
                if y % 2 == 0:
                    c0, c1 = cream[4], cream[2]
                else:
                    c0, c1 = cream[2], cream[3]
            else:
                c0, c1 = cream[2], cream[1]
            put_px(px, rx, y, c0)
            put_px(px, rx + 1, y, c1)

        # Rope knot & short tail on upper-front face
        put_px(px, rx - 1, 12, straw[0])
        put_px(px, rx, 12, cream[6])
        put_px(px, rx + 1, 12, cream[5])
        put_px(px, rx - 1, 13, cream[5])
        put_px(px, rx - 1, 14, cream[2])
        put_px(px, rx - 1, 15, straw[0])

    # Soft occlusion shadow cast by the helmet onto the right end of the canvas roll
    for y in range(12, 24):
        if px[17, y][3] == 255 and y >= 18:
            put_px(px, 17, y, wood[1])
        if px[18, y][3] == 255:
            put_px(px, 18, y, cedar[1] if y < 17 else wood[1])

    # 3. Brass diving helmet sitting beside the roll, seen from the side (facing RIGHT)
    # 3a. Flared brass corselet / shoulder collar base (x=17..30, y=21..27)
    corselet_spans = {
        21: (19, 28),
        22: (18, 29),
        23: (17, 30),
        24: (17, 30),
        25: (17, 30),
        26: (18, 29),
        27: (20, 27),
    }
    for y, (x0, x1) in corselet_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 27
                or (y - 1 in corselet_spans and (x < corselet_spans[y - 1][0] or x > corselet_spans[y - 1][1]))
                or (y + 1 in corselet_spans and (x < corselet_spans[y + 1][0] or x > corselet_spans[y + 1][1]))
            )
            if is_edge and y >= 22:
                put_px(px, x, y, yellow[0])
            else:
                if x <= 21 and y <= 24:
                    put_px(px, x, y, yellow[4])
                elif x <= 25 and y <= 25:
                    put_px(px, x, y, yellow[3])
                elif x <= 27 and y <= 25:
                    put_px(px, x, y, yellow[2])
                else:
                    put_px(px, x, y, yellow[1])

    put_px(px, 19, 23, yellow[5])
    put_px(px, 20, 22, yellow[5])
    # Breastplate rim bolts
    for bx, by in ((19, 25), (22, 26), (25, 26), (28, 25)):
        put_px(px, bx, by, yellow[5] if bx < 25 else yellow[4])

    # Thick brass neck-ring locking band (x=19..28, y=19..21)
    for x in range(19, 29):
        if x in (19, 28):
            put_px(px, x, 20, yellow[0])
            put_px(px, x, 21, yellow[0])
        else:
            put_px(px, x, 20, yellow[4] if x < 24 else yellow[3])
            put_px(px, x, 21, yellow[1])
    put_px(px, 21, 20, yellow[5])
    put_px(px, 25, 20, yellow[4])

    # 3b. Small steel air-hose inlet elbow on back-left profile (x=16..18, y=14..17)
    put_px(px, 17, 14, steel[0])
    put_px(px, 16, 15, steel[0])
    put_px(px, 16, 16, steel[0])
    put_px(px, 17, 17, steel[0])
    put_px(px, 17, 15, steel[5])
    put_px(px, 17, 16, steel[3])
    put_px(px, 18, 15, steel[4])
    put_px(px, 18, 16, steel[2])

    # 3c. Spherical brass helmet dome (x=18..29, y=8..19)
    dome_spans = {
        8: (21, 26),
        9: (20, 27),
        10: (19, 28),
        11: (18, 29),
        12: (18, 29),
        13: (18, 29),
        14: (18, 29),
        15: (18, 29),
        16: (18, 29),
        17: (18, 29),
        18: (19, 28),
        19: (20, 27),
    }
    for y, (x0, x1) in dome_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 8
                or (y - 1 in dome_spans and (x < dome_spans[y - 1][0] or x > dome_spans[y - 1][1]))
                or (y + 1 in dome_spans and (x < dome_spans[y + 1][0] or x > dome_spans[y + 1][1]))
            )
            if is_edge and y < 19:
                put_px(px, x, y, yellow[0])
            else:
                dist = math.hypot(x - 21.0, y - 11.0)
                if dist < 2.2:
                    put_px(px, x, y, yellow[5])
                elif dist < 4.3:
                    put_px(px, x, y, yellow[4])
                elif dist < 6.4:
                    put_px(px, x, y, yellow[3])
                elif dist < 8.2:
                    put_px(px, x, y, yellow[2])
                else:
                    put_px(px, x, y, yellow[1])

    # Top crown lifting lug (x=22..24, y=7..8)
    hline(px, 22, 24, 7, yellow[0])
    put_px(px, 22, 8, yellow[5])
    put_px(px, 23, 8, yellow[4])
    put_px(px, 24, 8, yellow[2])

    # 3d. Single round front faceplate seen from the side (facing RIGHT, x=24..30, y=11..18)
    # Snoot join crease on right side of dome
    put_px(px, 24, 12, yellow[2])
    put_px(px, 24, 13, yellow[2])
    put_px(px, 24, 14, yellow[2])
    put_px(px, 24, 15, yellow[1])
    put_px(px, 24, 16, yellow[1])
    put_px(px, 24, 17, yellow[1])

    # Brass bezel housing
    hline(px, 26, 28, 11, yellow[0])
    put_px(px, 25, 12, yellow[4])
    put_px(px, 26, 12, yellow[5])
    put_px(px, 27, 12, yellow[4])
    put_px(px, 28, 12, yellow[3])
    put_px(px, 29, 12, yellow[0])

    put_px(px, 25, 13, yellow[5])
    put_px(px, 25, 14, yellow[4])
    put_px(px, 25, 15, yellow[3])
    put_px(px, 25, 16, yellow[2])

    put_px(px, 29, 13, yellow[0])
    put_px(px, 30, 14, yellow[0])
    put_px(px, 30, 15, yellow[0])
    put_px(px, 29, 16, yellow[0])

    put_px(px, 25, 17, yellow[2])
    put_px(px, 26, 17, yellow[2])
    put_px(px, 27, 17, yellow[1])
    put_px(px, 28, 17, yellow[1])
    put_px(px, 29, 17, yellow[0])
    hline(px, 26, 28, 18, yellow[0])

    # Foreshortened round glass window facing right
    glass_pixels = {
        (26, 13): glass[1],
        (27, 13): glass[5],
        (28, 13): glass[6],
        (26, 14): glass[3],
        (27, 14): glass[6],
        (28, 14): glass[4],
        (29, 14): glass[2],
        (26, 15): glass[2],
        (27, 15): glass[4],
        (28, 15): glass[3],
        (29, 15): glass[1],
        (26, 16): glass[0],
        (27, 16): glass[2],
        (28, 16): glass[1],
    }
    for (gx, gy), gcol in glass_pixels.items():
        put_px(px, gx, gy, gcol)

    return img


def draw_ferry_ticket_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    white = PAL["white"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    red = PAL["red"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Opaque ground contact shadow under wide cradle stand & crank overhang
    hline(px, 2, 26, 28, pavement[0])
    hline(px, 2, 29, 29, pavement[0])
    hline(px, 4, 24, 30, pavement[0])
    hline(px, 3, 25, 29, ink[0])

    # 2. Short wooden cradle stand: horizontal base plinth + left upright fork
    # Base plinth (x=2..25, y=24..28) showing 3/4 top plane & front plank thickness
    hline(px, 3, 24, 24, darkwood[0])
    put_px(px, 2, 25, darkwood[0])
    put_px(px, 25, 25, darkwood[0])
    for x in range(3, 25):
        if x <= 6:
            put_px(px, x, 25, darkwood[5])
        elif x <= 20:
            put_px(px, x, 25, darkwood[2])
        else:
            put_px(px, x, 25, darkwood[4])

    put_px(px, 2, 26, darkwood[0])
    put_px(px, 25, 26, darkwood[0])
    for x in range(3, 25):
        if x <= 8:
            put_px(px, x, 26, darkwood[5])
        elif x <= 19:
            put_px(px, x, 26, darkwood[4])
        else:
            put_px(px, x, 26, darkwood[3])

    put_px(px, 2, 27, darkwood[0])
    put_px(px, 25, 27, darkwood[0])
    for x in range(3, 25):
        put_px(px, x, 27, darkwood[3] if x <= 13 else darkwood[2])
    # Brass corner joinery pins on stand base
    put_px(px, 5, 27, yellow[3])
    put_px(px, 22, 27, yellow[2])
    hline(px, 2, 25, 28, darkwood[0])

    # Left cradle fork upright (x=2..4, y=15..25)
    put_px(px, 3, 15, darkwood[0])
    put_px(px, 4, 15, darkwood[0])
    vline(px, 2, 16, 25, darkwood[0])
    for y in range(16, 25):
        put_px(px, 3, y, darkwood[5] if y <= 19 else darkwood[4])
        put_px(px, 4, y, darkwood[3] if y <= 20 else darkwood[2])
    # Left steel axle cap
    put_px(px, 3, 16, steel[5])
    put_px(px, 3, 17, steel[2])
    put_px(px, 5, 24, darkwood[3])

    # 3. Round horizontal wooden barrel drum (x=4..23, y=8..23) - NO front panel or window
    def drum_bounds(y):
        if y in (8, 23):
            return 6, 21
        if y in (9, 10, 21, 22):
            return 5, 22
        return 4, 23

    stave_colors = {
        9: (cedar[4], cedar[3]),
        10: (cedar[5], cedar[4]),
        11: (cedar[6], cedar[5]),
        12: (cedar[5], cedar[4]),
        13: (cedar[3], cedar[2]),  # horizontal stave seam 1
        14: (cedar[5], cedar[4]),
        15: (cedar[4], cedar[3]),
        16: (cedar[2], cedar[1]),  # horizontal stave seam 2
        17: (cedar[3], cedar[2]),
        18: (cedar[2], cedar[1]),
        19: (cedar[1], wood[2]),   # horizontal stave seam 3
        20: (cedar[1], wood[2]),
        21: (wood[2], wood[1]),
        22: (wood[1], wood[1]),
    }

    for y in range(8, 24):
        x0, x1 = drum_bounds(y)
        for x in range(x0, x1 + 1):
            is_left_hoop = (x == x0 + 1)
            is_right_hoop = (x == x1 - 1)
            if y in (8, 23):
                if is_left_hoop or is_right_hoop:
                    put_px(px, x, y, yellow[0])
                else:
                    put_px(px, x, y, wood[0])
            elif x == x0 or x == x1:
                put_px(px, x, y, wood[0])
            elif is_left_hoop or is_right_hoop:
                # Curved brass barrel hoops wrapping around left and right ends
                if y <= 10:
                    put_px(px, x, y, yellow[4])
                elif y <= 13:
                    put_px(px, x, y, yellow[5] if is_left_hoop else yellow[4])
                elif y <= 16:
                    put_px(px, x, y, yellow[3])
                elif y <= 19:
                    put_px(px, x, y, yellow[2])
                else:
                    put_px(px, x, y, yellow[1])
            else:
                c_left, c_right = stave_colors[y]
                if y == 14 and x > 11 and x <= 17:
                    put_px(px, x, y, cedar[4])
                else:
                    put_px(px, x, y, c_left if x <= 15 else c_right)

    # Subtle wood grain flecks & brass hoop rivets (strictly continuous wood staves on front)
    put_px(px, 9, 14, cedar[4])
    put_px(px, 10, 14, cedar[4])
    put_px(px, 17, 12, cedar[4])
    put_px(px, 11, 18, cedar[1])
    put_px(px, 18, 15, cedar[2])
    for ry, rcol in ((11, yellow[5]), (15, yellow[4]), (19, yellow[3])):
        lx0, rx1 = drum_bounds(ry)
        put_px(px, lx0 + 1, ry, rcol)
        put_px(px, rx1 - 1, ry, rcol)

    # 4. Top-plane brass slot & paper tickets sticking out of the top (x=9..18, y=2..12)
    # Brass slot escutcheon on upper surface of drum
    put_px(px, 9, 9, yellow[1])
    hline(px, 10, 17, 9, yellow[3])
    put_px(px, 18, 9, yellow[1])

    put_px(px, 9, 10, yellow[4])
    put_px(px, 9, 11, yellow[5])
    put_px(px, 18, 10, yellow[2])
    put_px(px, 18, 11, yellow[1])

    # Dark slot interior
    rect_fill(px, 10, 10, 17, 11, ink[0])

    # Bright front brass lip of slot on top plane
    put_px(px, 9, 12, yellow[2])
    hline(px, 10, 14, 12, yellow[5])
    hline(px, 15, 17, 12, yellow[4])
    put_px(px, 18, 12, yellow[1])

    # Ticket B (right/back cream ticket sticking up out of slot, x=13..18, y=3..10)
    hline(px, 14, 17, 3, cream[0])
    for y in range(4, 10):
        put_px(px, 13, y, cream[0])
        put_px(px, 18, y, cream[0])
        for x in range(14, 18):
            if y == 4:
                put_px(px, x, y, cream[6])
            elif y <= 7:
                put_px(px, x, y, cream[5] if x < 17 else cream[4])
            else:
                put_px(px, x, y, cream[4] if x < 17 else cream[3])
    # Tiny red ferry stamp mark on Ticket B
    put_px(px, 15, 5, red[3])
    put_px(px, 16, 5, red[4])
    hline(px, 14, 16, 10, cream[2])

    # Ticket A (left/front crisp white ticket sticking up out of slot, x=10..15, y=2..10)
    hline(px, 11, 14, 2, white[0])
    for y in range(3, 10):
        put_px(px, 10, y, white[0])
        put_px(px, 15, y, white[0])
        for x in range(11, 15):
            if y == 3:
                put_px(px, x, y, white[6] if x < 14 else white[5])
            elif y <= 6:
                put_px(px, x, y, white[6] if x < 13 else white[5])
            elif y <= 8:
                put_px(px, x, y, white[5] if x < 13 else white[4])
            else:
                put_px(px, x, y, white[3])
    # Printed blue ferry header stripe & serial line on Ticket A
    put_px(px, 11, 4, blue[3])
    put_px(px, 12, 4, blue[3])
    put_px(px, 13, 4, blue[4])
    put_px(px, 12, 6, blue[4])
    put_px(px, 13, 6, white[3])
    hline(px, 11, 14, 10, white[2])
    # Keep dark slot corners and front 1px slot gap visible around ticket bases
    put_px(px, 10, 10, ink[0])
    put_px(px, 17, 10, ink[0])
    hline(px, 10, 17, 11, ink[0])

    # 5. Right cradle fork upright & side crank handle (x=22..30, y=15..25)
    put_px(px, 23, 15, darkwood[0])
    put_px(px, 24, 15, darkwood[0])
    vline(px, 25, 16, 25, darkwood[0])
    for y in range(16, 25):
        put_px(px, 23, y, darkwood[4] if y <= 19 else darkwood[3])
        put_px(px, 24, y, darkwood[5] if y == 16 else (darkwood[3] if y <= 20 else darkwood[2]))
    put_px(px, 22, 24, darkwood[2])

    # Steel axle hub, horizontal shaft, vertical crank arm
    hline(px, 25, 27, 15, steel[0])
    put_px(px, 24, 16, steel[5])
    put_px(px, 25, 16, steel[6])
    put_px(px, 26, 16, steel[5])
    put_px(px, 27, 16, steel[4])
    put_px(px, 28, 16, steel[0])

    put_px(px, 24, 17, steel[2])
    put_px(px, 25, 17, steel[3])
    put_px(px, 26, 17, steel[0])
    put_px(px, 27, 17, steel[5])
    put_px(px, 28, 17, steel[0])

    for y, s_col in ((18, steel[4]), (19, steel[4]), (20, steel[3]), (21, steel[2])):
        put_px(px, 26, y, steel[0])
        put_px(px, 27, y, s_col)
    put_px(px, 28, 18, steel[0])
    put_px(px, 27, 22, steel[0])

    # Turned wooden crank handle grip jutting right (x=28..30, y=19..22)
    put_px(px, 28, 19, floorwood[0])
    put_px(px, 29, 19, floorwood[0])
    put_px(px, 28, 20, floorwood[5])
    put_px(px, 29, 20, floorwood[4])
    put_px(px, 30, 20, floorwood[0])
    put_px(px, 28, 21, floorwood[3])
    put_px(px, 29, 21, floorwood[2])
    put_px(px, 30, 21, floorwood[0])
    put_px(px, 28, 22, floorwood[0])
    put_px(px, 29, 22, floorwood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-diver-suit-roll": draw_diver_suit_roll(),
        "fa-ferry-ticket-drum": draw_ferry_ticket_drum(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()