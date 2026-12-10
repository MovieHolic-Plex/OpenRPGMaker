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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def draw_rice_paddle_statue():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    kr = PAL["kuro"]
    ink = PAL["ink"]

    # Ground contact shadow beneath square black plinth
    hline(img, 4, 28, 46, ink[0])
    hline(img, 6, 27, 47, kr[0])
    put(img, 29, 44, ink[0])
    put(img, 29, 45, ink[0])

    # Square black plinth: top plane (3/4 view: y=31..38) + front face (y=39..45)
    draw.rectangle([4, 31, 27, 38], fill=kr[3], outline=kr[0])
    # Top plane lighting (top-left lit, right/back shaded)
    fill_rect(img, 5, 32, 15, 35, kr[4])
    hline(img, 5, 11, 36, kr[4])
    put(img, 5, 32, kr[5])
    put(img, 6, 32, kr[5])
    put(img, 5, 33, kr[5])
    fill_rect(img, 20, 32, 26, 37, kr[2])
    # Cast shadow from paddle & collar onto right side of plinth top plane
    fill_rect(img, 19, 34, 23, 37, kr[1])
    fill_rect(img, 24, 35, 25, 37, kr[2])

    # Crisp top-front bevel highlight of square plinth
    hline(img, 5, 16, 38, kr[5])
    hline(img, 17, 23, 38, kr[4])
    hline(img, 24, 26, 38, kr[3])

    # Plinth front vertical face (y=39..42)
    fill_rect(img, 4, 39, 27, 42, kr[0])
    vline(img, 5, 39, 42, kr[3])
    fill_rect(img, 6, 39, 16, 42, kr[2])
    fill_rect(img, 17, 39, 26, 42, kr[1])

    # Recessed front architectural panel
    hline(img, 7, 24, 40, kr[0])
    hline(img, 8, 15, 41, kr[1])
    hline(img, 16, 23, 41, kr[0])
    put(img, 7, 41, kr[0])
    put(img, 24, 41, kr[2])
    hline(img, 7, 16, 42, kr[3])
    hline(img, 17, 24, 42, kr[2])

    # Stepped wider plinth foot molding (y=43..45, x=3..28)
    fill_rect(img, 3, 43, 28, 45, kr[0])
    hline(img, 4, 14, 43, kr[4])
    hline(img, 15, 21, 43, kr[3])
    hline(img, 22, 27, 43, kr[2])
    hline(img, 4, 15, 44, kr[2])
    hline(img, 16, 27, 44, kr[1])

    # Raised square socket collar on plinth top plane (x=10..21, y=32..36)
    fill_rect(img, 10, 32, 21, 36, kr[0])
    hline(img, 11, 16, 33, kr[5])
    hline(img, 17, 20, 33, kr[3])
    hline(img, 11, 15, 34, kr[4])
    hline(img, 16, 20, 34, kr[2])
    hline(img, 11, 16, 35, kr[4])
    hline(img, 17, 20, 35, kr[3])
    hline(img, 11, 15, 36, kr[2])
    hline(img, 16, 20, 36, kr[1])

    # Monumental honey-colored rice paddle spans (blade-up oval + sturdy neck)
    spans = {
        1: (12, 19),
        2: (9, 22),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
        6: (6, 25),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (10, 21),
        24: (11, 20),
        25: (12, 19),
        26: (12, 19),
        27: (13, 18),
        28: (13, 18),
        29: (13, 18),
        30: (13, 18),
        31: (13, 18),
        32: (13, 18),
        33: (13, 18),
        34: (13, 18),
    }

    paddle_pixels = set()
    for y, (xl, xr) in spans.items():
        for x in range(xl, xr + 1):
            paddle_pixels.add((x, y))

    # Fill honey wood interior with 3/4 top thickness bevel, scooped oval face & side depth
    for y, (xl, xr) in spans.items():
        for x in range(xl, xr + 1):
            is_edge = (
                (x - 1, y) not in paddle_pixels
                or (x + 1, y) not in paddle_pixels
                or (x, y - 1) not in paddle_pixels
            )
            if y == 34:
                # Base of shaft seated into black socket
                if x in (xl, xr):
                    put(img, x, y, fw[0])
                elif x == xl + 1:
                    put(img, x, y, fw[3])
                elif x == xr - 1:
                    put(img, x, y, fw[1])
                else:
                    put(img, x, y, fw[2])
                continue

            if is_edge:
                put(img, x, y, fw[0])
                continue

            if y >= 26:
                # Thick wooden neck/shaft
                if x == xl + 1:
                    put(img, x, y, fw[4])
                elif x == xl + 2:
                    put(img, x, y, fw[3])
                elif x == xr - 1:
                    put(img, x, y, fw[1])
                else:
                    put(img, x, y, fw[2])
            else:
                # Broad oval blade
                # Visible 3/4 top thickness plane along upper arch (y=2..4)
                if y == 2:
                    put(img, x, y, fw[5] if x <= 17 else fw[4])
                elif y == 3:
                    put(img, x, y, fw[4] if x <= 18 else fw[3])
                elif y == 4 and 9 <= x <= 22:
                    # Front crest rim highlight separating top plane from broad face
                    put(img, x, y, fw[5] if x <= 16 else fw[4])
                elif x == xr - 1:
                    # Shaded right slab thickness
                    put(img, x, y, fw[1])
                elif x == xr - 2 and y >= 6:
                    put(img, x, y, fw[2])
                elif x == xl + 1:
                    # Lit left rim bevel
                    put(img, x, y, fw[5] if y <= 17 else fw[4])
                else:
                    # Slightly scooped honey wood face with diagonal light & subtle grain
                    diag = (x - 6) + (y - 5) * 0.75
                    if diag < 9.5:
                        col = fw[4]
                    elif diag < 18.5:
                        col = fw[3]
                    else:
                        col = fw[2]
                    # Subtle curved wood-grain texture
                    if x in (9, 21) and 8 <= y <= 19 and (y % 3 == 0):
                        col = fw[4] if x == 9 else fw[2]
                    if x == 8 and 7 <= y <= 15:
                        col = fw[3]  # subtle inner scoop shadow just inside bright left rim
                    put(img, x, y, col)

    # Dark socket seam at base of paddle shaft
    hline(img, 13, 18, 35, kr[0])

    # Raised golden grain stalk down broad oval face (y=6..25)
    # Map (x, y) -> shade index in yellow[0..5]
    gold_pixels = {}

    # Central golden stem (x=15..16, y=8..25)
    for y in range(8, 25):
        gold_pixels[(15, y)] = 4 if y <= 16 else 3
        gold_pixels[(16, y)] = 2 if y <= 18 else 1
    gold_pixels[(15, 25)] = 2
    gold_pixels[(16, 25)] = 0

    # Top terminal grain (y=6..8)
    gold_pixels[(15, 6)] = 5
    gold_pixels[(16, 6)] = 3
    gold_pixels[(15, 7)] = 4
    gold_pixels[(16, 7)] = 2

    # Four pairs of plump sculpted golden grains branching along the stalk
    grain_pairs = [
        # Pair 1 (y=9..11)
        {
            (12, 9): 5, (13, 9): 4, (12, 10): 4, (13, 10): 3, (14, 10): 2, (13, 11): 1,
            (18, 9): 4, (19, 9): 3, (17, 10): 3, (18, 10): 2, (19, 10): 1, (18, 11): 0,
        },
        # Pair 2 (y=12..14)
        {
            (11, 12): 5, (12, 12): 4, (11, 13): 4, (12, 13): 3, (13, 13): 3, (13, 14): 2, (14, 14): 1,
            (19, 12): 4, (20, 12): 3, (18, 13): 3, (19, 13): 2, (20, 13): 1, (17, 14): 2, (18, 14): 0,
        },
        # Pair 3 (y=16..18)
        {
            (11, 16): 5, (12, 16): 4, (11, 17): 4, (12, 17): 3, (13, 17): 3, (13, 18): 2, (14, 18): 1,
            (19, 16): 4, (20, 16): 3, (18, 17): 3, (19, 17): 2, (20, 17): 1, (17, 18): 2, (18, 18): 0,
        },
        # Pair 4 (y=20..22)
        {
            (12, 20): 5, (13, 20): 4, (12, 21): 4, (13, 21): 3, (14, 21): 2, (14, 22): 1,
            (18, 20): 4, (19, 20): 3, (17, 21): 3, (18, 21): 2, (19, 21): 1, (17, 22): 0,
        },
        # Base leaf-sheath clasp (y=23..24)
        {
            (14, 23): 3, (14, 24): 2,
            (17, 23): 2, (17, 24): 0,
        },
    ]
    for gp in grain_pairs:
        gold_pixels.update(gp)

    # Relief shadow cast by raised golden stalk onto honey wood (+1, +1)
    for (gx, gy) in gold_pixels:
        if (gx + 1, gy + 1) not in gold_pixels and (gx + 1, gy + 1) in paddle_pixels:
            put(img, gx + 1, gy + 1, fw[1])
        if (gx, gy + 1) not in gold_pixels and (gx, gy + 1) in paddle_pixels and gy >= 9:
            put(img, gx, gy + 1, yl[0])

    # Paint golden grain stalk pixels
    for (gx, gy), shade in gold_pixels.items():
        put(img, gx, gy, yl[shade])

    return img


def draw_bud_brazier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    rd = PAL["red"]
    og = PAL["orange"]
    kr = PAL["kuro"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow under soot-dark foot
    hline(img, 8, 24, 29, ink[0])
    hline(img, 10, 23, 30, kr[0])
    put(img, 24, 28, ink[0])
    put(img, 25, 29, ink[0])

    # Soot-dark ceramic foot beneath the round belly (y=25..29, x=8..23)
    hline(img, 10, 21, 25, kr[0])
    hline(img, 11, 14, 25, kr[2])
    hline(img, 15, 20, 25, kr[1])

    hline(img, 9, 22, 26, kr[0])
    hline(img, 10, 13, 26, kr[3])
    hline(img, 14, 17, 26, kr[2])
    hline(img, 18, 21, 26, kr[1])

    hline(img, 8, 23, 27, kr[0])
    hline(img, 9, 12, 27, kr[3])
    hline(img, 13, 16, 27, kr[2])
    hline(img, 17, 22, 27, kr[1])

    hline(img, 9, 22, 28, kr[0])
    hline(img, 11, 14, 28, kr[2])
    hline(img, 15, 19, 28, kr[1])
    hline(img, 11, 20, 29, kr[0])

    # Back three thick crown points (Point 1: Back-Center, Point 2: Far-Left, Point 3: Far-Right)
    # Point 1: Back-center thick crown point (x=11..20, y=1..8)
    hline(img, 15, 16, 1, rd[0])
    hline(img, 14, 17, 2, rd[0])
    put(img, 15, 2, rd[4])
    put(img, 16, 2, rd[3])
    hline(img, 13, 18, 3, rd[0])
    hline(img, 14, 15, 3, rd[4])
    hline(img, 16, 17, 3, rd[3])
    hline(img, 12, 19, 4, rd[0])
    put(img, 13, 4, rd[4])
    hline(img, 14, 17, 4, rd[2])
    put(img, 18, 4, rd[3])
    hline(img, 11, 20, 5, rd[0])
    put(img, 12, 5, rd[3])
    hline(img, 13, 18, 5, rd[2])
    put(img, 19, 5, rd[2])
    fill_rect(img, 10, 6, 21, 8, rd[1])
    hline(img, 10, 21, 6, rd[0])
    hline(img, 12, 19, 6, rd[2])

    # Point 2: Far-left thick crown point (x=3..10, y=3..12)
    hline(img, 5, 6, 3, rd[0])
    hline(img, 4, 8, 4, rd[0])
    hline(img, 5, 6, 4, rd[5])
    put(img, 7, 4, rd[4])
    hline(img, 3, 9, 5, rd[0])
    hline(img, 4, 6, 5, rd[5])
    hline(img, 7, 8, 5, rd[4])
    hline(img, 3, 10, 6, rd[0])
    hline(img, 4, 6, 6, rd[4])
    hline(img, 7, 9, 6, rd[3])
    for y in range(7, 13):
        hline(img, 3, 9, y, rd[3])
        put(img, 3, y, rd[0])
        hline(img, 4, 5, y, rd[4])
        put(img, 9, y, rd[0] if y <= 8 else rd[2])

    # Point 3: Far-right thick crown point (x=21..28, y=3..12)
    hline(img, 25, 26, 3, rd[0])
    hline(img, 23, 27, 4, rd[0])
    hline(img, 24, 25, 4, rd[4])
    put(img, 26, 4, rd[3])
    hline(img, 22, 28, 5, rd[0])
    hline(img, 23, 25, 5, rd[4])
    hline(img, 26, 27, 5, rd[3])
    hline(img, 21, 28, 6, rd[0])
    hline(img, 22, 24, 6, rd[3])
    hline(img, 25, 27, 6, rd[2])
    for y in range(7, 13):
        hline(img, 22, 28, y, rd[2])
        put(img, 28, y, rd[0])
        hline(img, 26, 27, y, rd[1])
        put(img, 22, y, rd[0] if y <= 8 else rd[1])

    # Glowing mound of chunky orange coals inside the open bowl (visible across top & between all 5 points)
    coal_spans = {
        6: (9, 22),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (11, 20),
        14: (13, 18),
    }
    for y, (xl, xr) in coal_spans.items():
        for x in range(xl, xr + 1):
            if y == 6 and x in (9, 22):
                put(img, x, y, og[0])
            elif x in (xl, xr):
                put(img, x, y, og[0])
            else:
                put(img, x, y, og[2])

    # Chunky discrete coal lumps, dark ember seams & white-hot orange cores
    coal_nuggets = [
        # Back-left notch coal
        [(10, 6, 3), (11, 6, 4), (9, 7, 3), (10, 7, 5), (11, 7, 4), (12, 7, 1)],
        # Back-center coals
        [(13, 6, 3), (14, 6, 4), (15, 6, 3), (14, 7, 5), (15, 7, 4), (16, 7, 2)],
        [(17, 6, 3), (18, 6, 4), (17, 7, 4), (18, 7, 5), (19, 7, 3)],
        # Back-right notch coal
        [(20, 6, 3), (21, 6, 2), (20, 7, 4), (21, 7, 3), (22, 7, 2)],
        # Front-left notch coals (visible between Point 2 & Point 4 at x=5..8, y=8..11)
        [(6, 8, 4), (7, 8, 5), (8, 8, 3), (5, 9, 3), (6, 9, 5), (7, 9, 4), (6, 10, 4), (7, 10, 3), (6, 11, 3)],
        # Mid bowl coals
        [(9, 8, 0), (10, 8, 3), (11, 8, 4), (12, 8, 5), (13, 8, 3), (14, 8, 0)],
        [(15, 8, 4), (16, 8, 5), (17, 8, 4), (18, 8, 1), (19, 8, 3), (20, 8, 4)],
        # Front-right notch coals (visible between Point 5 & Point 3 at x=23..26, y=8..11)
        [(23, 8, 3), (24, 8, 5), (25, 8, 4), (24, 9, 4), (25, 9, 5), (26, 9, 2), (24, 10, 3), (25, 10, 4), (25, 11, 3)],
        # Central deep V-notch glowing coals (x=12..19, y=9..13)
        [(13, 9, 4), (14, 9, 5), (15, 9, 4), (16, 9, 2), (17, 9, 4), (18, 9, 5)],
        [(13, 10, 3), (14, 10, 4), (15, 10, 0), (16, 10, 4), (17, 10, 5), (18, 10, 3)],
        [(13, 11, 4), (14, 11, 5), (15, 11, 4), (16, 11, 3), (17, 11, 4), (18, 11, 2)],
        [(14, 12, 4), (15, 12, 5), (16, 12, 4), (17, 12, 3)],
        [(14, 13, 3), (15, 13, 4), (16, 13, 4), (17, 13, 2)],
    ]
    for nug in coal_nuggets:
        for cx, cy, shade in nug:
            put(img, cx, cy, og[shade])

    # Front wall profile: Point 4 (front-left peak x=9..10, y=7), front-center V-notch (x=13..18),
    # Point 5 (front-right peak x=21..22, y=7), plus left & right notches
    front_top = {
        2: 13,
        3: 11,
        4: 10,
        5: 11,
        6: 12,
        7: 11,
        8: 9,
        9: 7,
        10: 7,
        11: 8,
        12: 10,
        13: 12,
        14: 13,
        15: 14,
        16: 14,
        17: 13,
        18: 12,
        19: 10,
        20: 8,
        21: 7,
        22: 7,
        23: 9,
        24: 11,
        25: 12,
        26: 11,
        27: 10,
        28: 11,
        29: 13,
    }

    belly_spans = {
        7: (9, 22),
        8: (8, 23),
        9: (8, 23),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (5, 26),
        22: (6, 25),
        23: (8, 23),
        24: (10, 21),
        25: (12, 19),
    }

    front_pixels = set()
    for y, (xl, xr) in belly_spans.items():
        for x in range(xl, xr + 1):
            if x in front_top and y >= front_top[x]:
                front_pixels.add((x, y))

    for (x, y) in sorted(front_pixels):
        yt = front_top[x]
        is_left_out = (x - 1, y) not in front_pixels and x <= 5
        is_right_out = (x + 1, y) not in front_pixels and x >= 26
        is_bottom_edge = (x, y + 1) not in front_pixels
        is_rim_outline = y == yt

        if is_left_out or is_right_out or is_bottom_edge or is_rim_outline:
            # Soot-dark transition right where belly meets soot foot
            if y == 25:
                put(img, x, y, kr[0])
            else:
                put(img, x, y, rd[0])
            continue

        # Thick 2px 3/4 top bevel on front crown points & glowing fire-lit notch lips
        if y in (yt + 1, yt + 2):
            if 8 <= x <= 12:
                # Point 4 thick crown bevel (top-left lit)
                put(img, x, y, rd[5] if (y == yt + 1 and x <= 10) else rd[4])
                continue
            if 19 <= x <= 23:
                # Point 5 thick crown bevel
                put(img, x, y, rd[4] if (y == yt + 1 and x <= 21) else rd[3])
                continue
            if y == yt + 1 and (13 <= x <= 18 or 5 <= x <= 7 or 24 <= x <= 26):
                # Warm fire-lit inner notch lip
                put(img, x, y, rd[4] if x <= 18 else rd[3])
                continue

        # Spherical red earthenware belly shading (top-left light + subtle bud lobe creases)
        dx = (x - 10.5) / 11.0
        dy = (y - 14.5) / 8.5
        dist = math.sqrt(dx * dx + dy * dy)

        if dist < 0.36:
            col = rd[5] if (7 <= x <= 9 and 14 <= y <= 15) else rd[4]
        elif dist < 0.78:
            col = rd[4] if (x <= 12 and y <= 18) else rd[3]
        elif dist < 1.18:
            col = rd[2]
        else:
            col = rd[1]

        # Subtle bud-petal vertical crease shading below the front notches
        if x in (7, 15, 24) and yt + 3 <= y <= 20:
            if col == rd[4]:
                col = rd[3]
            elif col == rd[3]:
                col = rd[2]

        # Bottom soot creeping onto very bottom of belly
        if y == 24 and 13 <= x <= 20:
            col = rd[1]

        put(img, x, y, col)

    return img


def draw_robe_roll():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    og = PAL["orange"]
    mp = PAL["maple"]
    kr = PAL["kuro"]
    ink = PAL["ink"]

    # Ground contact shadow beneath cylinder roll and spread swallowtails
    hline(img, 4, 15, 13, ink[0])
    hline(img, 5, 14, 14, kr[0])
    hline(img, 15, 28, 14, ink[0])
    hline(img, 27, 29, 13, ink[0])

    # Right half: Red-lined end spread into two swallowtail points across the ground (x=12..30, y=3..13)
    # Upper swallowtail point reaches (29, 4..5); V-notch cuts back to x=21 at y=8;
    # Lower swallowtail point reaches (30, 11..12)
    tail_spans = {
        3: (17, 25),
        4: (14, 29),
        5: (13, 28),
        6: (13, 26),
        7: (13, 23),
        8: (13, 21),
        9: (13, 23),
        10: (13, 26),
        11: (13, 29),
        12: (13, 30),
        13: (15, 28),
    }

    tail_pixels = set()
    for y, (xl, xr) in tail_spans.items():
        for x in range(xl, xr + 1):
            tail_pixels.add((x, y))

    for (x, y) in sorted(tail_pixels):
        xl, xr = tail_spans[y]

        # Turned-back crimson red lining fold along upper swallowtail edge & tip (y=3..5, x>=19)
        is_upper_lining_fold = (
            (y == 3 and 19 <= x <= 25)
            or (y == 4 and 21 <= x <= 29)
            or (y == 5 and 26 <= x <= 28)
        )
        # Crimson red lining hem visible along swallowtail V-notch & front/bottom underside edge
        is_notch_lining = (x >= xr - 2 and 5 <= y <= 11)
        is_bottom_lining = (y == 12 and x >= 15) or (y == 13)

        is_red_lining = is_upper_lining_fold or is_notch_lining or is_bottom_lining

        is_outer_edge = (
            (x + 1, y) not in tail_pixels
            or (x, y - 1) not in tail_pixels
            or (x, y + 1) not in tail_pixels
        )

        if is_red_lining:
            if is_outer_edge:
                # Keep sharp point tips readable while outlining red lining in maple[0]
                if (x, y) in ((29, 4), (30, 12)):
                    put(img, x, y, mp[0])
                elif y == 3 or y == 13 or (x == xr):
                    put(img, x, y, mp[0])
                else:
                    put(img, x, y, mp[2])
            else:
                if y <= 5:
                    put(img, x, y, mp[4] if x <= 25 else mp[3])
                elif y <= 9:
                    put(img, x, y, mp[3])
                else:
                    put(img, x, y, mp[2] if x <= 25 else mp[3])
        else:
            # Saffron top plane of the spread swallowtail cloth
            if is_outer_edge:
                put(img, x, y, og[0])
            elif x <= 16:
                # Tucked shadow emerging from beneath the rolled sash
                put(img, x, y, og[1] if x <= 15 else og[2])
            else:
                # Broad saffron fabric ripples across the floor
                if (y in (5, 6) and 18 <= x <= 22) or (y in (9, 10) and 19 <= x <= 23):
                    put(img, x, y, og[5])
                elif y <= 7 or (y in (9, 10) and x <= 24):
                    put(img, x, y, og[4])
                else:
                    put(img, x, y, og[3])

    # Subtle fold shadow line along the turned-over red lapel on the upper swallowtail
    hline(img, 20, 25, 5, mp[1])
    put(img, 28, 4, mp[3])
    put(img, 29, 12, mp[3])

    # Left half: Broad saffron sash lying rolled on its side (x=2..17, y=1..12)
    # 3/4 cylindrical bolster from back-right (x=8..17, y=1..8) to front-left spiral face (x=2..10, y=4..12)
    roll_spans = {
        1: (10, 15),
        2: (8, 16),
        3: (6, 17),
        4: (4, 17),
        5: (3, 17),
        6: (2, 17),
        7: (2, 16),
        8: (2, 15),
        9: (2, 14),
        10: (2, 13),
        11: (3, 12),
        12: (4, 10),
    }
    roll_pixels = set()
    for y, (xl, xr) in roll_spans.items():
        for x in range(xl, xr + 1):
            roll_pixels.add((x, y))

    for (x, y) in sorted(roll_pixels):
        is_edge = (
            (x - 1, y) not in roll_pixels
            or (x + 1, y) not in roll_pixels
            or (x, y - 1) not in roll_pixels
            or (x, y + 1) not in roll_pixels
        )
        if is_edge:
            put(img, x, y, og[0])
            continue

        # Broad top cylindrical surface (y=2..6) curving down into shaded lower-right flank (y=7..11)
        if y <= 3:
            put(img, x, y, og[5] if x <= 13 else og[4])
        elif y == 4:
            put(img, x, y, og[5] if x <= 12 else og[4])
        elif y == 5:
            put(img, x, y, og[4] if x <= 13 else og[3])
        elif y == 6:
            put(img, x, y, og[3] if x <= 14 else og[2])
        elif y in (7, 8):
            put(img, x, y, og[2] if x <= 12 else og[1])
        else:
            put(img, x, y, og[1])

    # Cloth wrap crease across top/side of saffron cylinder
    put(img, 12, 2, og[4])
    put(img, 13, 3, og[3])
    put(img, 14, 4, og[3])
    put(img, 14, 5, og[2])
    put(img, 13, 7, og[1])

    # Front-left spiral end-face of the roll (x=2..10, y=4..12) showing coiled saffron & red lining
    end_face_spans = {
        4: (5, 8),
        5: (3, 9),
        6: (2, 10),
        7: (2, 10),
        8: (2, 10),
        9: (2, 10),
        10: (2, 10),
        11: (3, 9),
        12: (4, 8),
    }
    end_pixels = set()
    for y, (xl, xr) in end_face_spans.items():
        for x in range(xl, xr + 1):
            end_pixels.add((x, y))

    # Paint foreshortened oval end-face rim and saffron coil body
    for (x, y) in sorted(end_pixels):
        on_outer = (x, y) not in roll_pixels or (
            (x - 1, y) not in roll_pixels
            or (x, y - 1) not in roll_pixels
            or (x, y + 1) not in roll_pixels
        )
        on_right_rim = (x + 1, y) not in end_pixels
        if on_outer:
            put(img, x, y, og[0])
        elif on_right_rim:
            # Subtle crease separating front spiral end-face from cylinder flank
            put(img, x, y, og[2] if y <= 7 else og[1])
        else:
            put(img, x, y, og[4] if (x + y <= 13) else og[3])

    # Crisp red-lined spiral coil inside the rolled end-face (maple ramp)
    spiral_red = {
        (5, 6): mp[3],
        (6, 6): mp[3],
        (7, 6): mp[3],
        (8, 7): mp[2],
        (8, 8): mp[2],
        (8, 9): mp[1],
        (7, 10): mp[1],
        (6, 10): mp[1],
        (5, 10): mp[2],
        (4, 9): mp[2],
        (4, 8): mp[3],
        (6, 8): mp[3],
        (5, 8): mp[2],
    }
    spiral_saffron_core = {
        (5, 7): og[5],
        (6, 7): og[4],
        (7, 7): og[4],
        (7, 8): og[3],
        (7, 9): og[2],
        (6, 9): og[3],
        (5, 9): og[3],
    }
    for (sx, sy), col in spiral_saffron_core.items():
        put(img, sx, sy, col)
    for (sx, sy), col in spiral_red.items():
        put(img, sx, sy, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rice-paddle-statue", (32, 48), draw_rice_paddle_statue()),
        ("fa-temple-bud-brazier", (32, 32), draw_bud_brazier()),
        ("fa-temple-robe-roll", (32, 16), draw_robe_roll()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()