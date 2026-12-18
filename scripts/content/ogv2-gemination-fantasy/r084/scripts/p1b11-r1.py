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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in C.values() for (r, g, b, _) in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def draw_pirate_hook_coat_tree():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    kuro = C["kuro"]
    red = C["red"]
    brass = C["yellow"]
    ink = C["ink"]
    pave = C["pavement"]

    # 1. Soft opaque contact shadows under the three feet and central pedestal arch
    hline(img, 3, 9, 40, pave[0])
    hline(img, 4, 8, 39, ink[0])
    hline(img, 22, 29, 40, pave[0])
    hline(img, 23, 28, 39, ink[0])
    for y, (x0, x1) in [(38, (9, 22)), (39, (10, 21)), (40, (11, 20))]:
        hline(img, x0, x1, y, pave[0])
    hline(img, 10, 21, 38, ink[0])
    hline(img, 11, 20, 39, ink[0])
    hline(img, 11, 21, 45, pave[0])
    hline(img, 12, 20, 46, pave[0])
    hline(img, 12, 19, 45, ink[0])

    # 2. Heavy three-footed base (3/4 top-down: central flared hub + left, right, and front-center feet)
    hub_spans = {
        27: (11, 20),
        28: (10, 21),
        29: (10, 21),
        30: (9, 22),
        31: (9, 22),
        32: (8, 23),
        33: (8, 23),
        34: (8, 23),
        35: (9, 22),
        36: (10, 21),
        37: (11, 20),
    }
    for y, (x0, x1) in hub_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27 or y == 37:
                col = kuro[0]
            elif y <= 31:
                if x <= 13:
                    col = kuro[5]
                elif x <= 16:
                    col = kuro[4]
                elif x <= 18:
                    col = kuro[3]
                else:
                    col = kuro[2]
            else:
                if x <= 12:
                    col = kuro[4]
                elif x <= 15:
                    col = kuro[3]
                elif x <= 18:
                    col = kuro[2]
                else:
                    col = kuro[1]
            put(img, x, y, col)

    hline(img, 12, 16, 28, kuro[5])
    hline(img, 17, 19, 28, kuro[3])
    put(img, 13, 29, kuro[6])
    put(img, 14, 29, kuro[5])

    # Left foot (#1) sweeping out-left with flat top pad & thick front face (x=2..10, y=32..39)
    left_foot = {
        32: [(6, 9, kuro[0])],
        33: [(4, 5, kuro[0]), (6, 8, kuro[5]), (9, 9, kuro[4])],
        34: [(3, 3, kuro[0]), (4, 7, kuro[5]), (8, 9, kuro[4])],
        35: [(2, 2, kuro[0]), (3, 5, kuro[5]), (6, 7, kuro[4]), (8, 9, kuro[3])],
        36: [(2, 2, kuro[0]), (3, 6, kuro[4]), (7, 8, kuro[2]), (9, 10, kuro[0])],
        37: [(2, 2, kuro[0]), (3, 5, kuro[3]), (6, 7, kuro[2]), (8, 8, kuro[0])],
        38: [(2, 2, kuro[0]), (3, 5, kuro[2]), (6, 7, kuro[1]), (8, 8, kuro[0])],
        39: [(3, 7, kuro[0])],
    }
    for y, segs in left_foot.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)
    put(img, 4, 34, kuro[6])
    put(img, 5, 34, kuro[6])

    # Right foot (#2) sweeping out-right (shaded darker for top-left light)
    right_foot = {
        32: [(22, 25, kuro[0])],
        33: [(22, 22, kuro[3]), (23, 25, kuro[4]), (26, 27, kuro[0])],
        34: [(22, 23, kuro[3]), (24, 27, kuro[4]), (28, 28, kuro[0])],
        35: [(22, 23, kuro[2]), (24, 26, kuro[4]), (27, 28, kuro[3]), (29, 29, kuro[0])],
        36: [(21, 22, kuro[0]), (23, 24, kuro[2]), (25, 28, kuro[3]), (29, 29, kuro[0])],
        37: [(23, 23, kuro[0]), (24, 26, kuro[2]), (27, 28, kuro[1]), (29, 29, kuro[0])],
        38: [(23, 23, kuro[0]), (24, 25, kuro[1]), (26, 28, kuro[1]), (29, 29, kuro[0])],
        39: [(24, 28, kuro[0])],
    }
    for y, segs in right_foot.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # Front-center foot (#3) projecting toward viewer with visible lit top plane & chunky front cliff
    front_foot = {
        33: [(13, 18, kuro[0])],
        34: [(12, 12, kuro[0]), (13, 15, kuro[5]), (16, 17, kuro[4]), (18, 18, kuro[3]), (19, 19, kuro[0])],
        35: [(12, 12, kuro[0]), (13, 15, kuro[5]), (16, 17, kuro[4]), (18, 18, kuro[3]), (19, 19, kuro[0])],
        36: [(12, 12, kuro[0]), (13, 15, kuro[5]), (16, 17, kuro[4]), (18, 18, kuro[2]), (19, 19, kuro[0])],
        37: [(11, 11, kuro[0]), (12, 15, kuro[5]), (16, 17, kuro[4]), (18, 19, kuro[3]), (20, 20, kuro[0])],
        38: [(11, 11, kuro[0]), (12, 15, kuro[5]), (16, 17, kuro[4]), (18, 19, kuro[3]), (20, 20, kuro[0])],
        39: [(11, 11, kuro[0]), (12, 14, kuro[6]), (15, 17, kuro[4]), (18, 19, kuro[3]), (20, 20, kuro[0])],
        40: [(11, 11, kuro[0]), (12, 15, kuro[4]), (16, 17, kuro[3]), (18, 19, kuro[2]), (20, 20, kuro[0])],
        41: [(11, 11, kuro[0]), (12, 15, kuro[3]), (16, 19, kuro[2]), (20, 20, kuro[0])],
        42: [(11, 11, kuro[0]), (12, 15, kuro[2]), (16, 19, kuro[1]), (20, 20, kuro[0])],
        43: [(11, 11, kuro[0]), (12, 15, kuro[2]), (16, 19, kuro[1]), (20, 20, kuro[0])],
        44: [(12, 19, kuro[0])],
    }
    for y, segs in front_foot.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # 3. Short black post (x=12..19, y=8..27) + 3/4 top cap/finial (y=2..9)
    post_cols = {12: kuro[0], 13: kuro[3], 14: kuro[5], 15: kuro[4], 16: kuro[3], 17: kuro[2], 18: kuro[1], 19: kuro[0]}
    for y in range(8, 28):
        for x, col in post_cols.items():
            put(img, x, y, col)

    # Turned waist ring just above base (curved downward in front for 3/4 cylinder depth)
    for x in range(11, 21):
        dy = 1 if 13 <= x <= 18 else 0
        if x in (11, 20):
            put(img, x, 25 + dy, kuro[0])
            put(img, x, 26 + dy, kuro[0])
        else:
            top_c = kuro[5] if x <= 15 else (kuro[4] if x <= 17 else kuro[2])
            bot_c = kuro[3] if x <= 15 else kuro[1]
            put(img, x, 25 + dy, top_c)
            put(img, x, 26 + dy, bot_c)
            put(img, x, 27 + dy, kuro[0])

    # Central mounting collar ring between the two cuffs (y=14..23)
    for y in range(14, 24):
        for x in range(12, 20):
            if x in (12, 19):
                put(img, x, y, kuro[0])
            elif y == 14:
                put(img, x, y, kuro[0])
            elif y == 15:
                put(img, x, y, kuro[5] if x <= 16 else kuro[3])
            elif y == 23:
                put(img, x, y, kuro[0])

    # Turned black post top cap with clearly visible 3/4 elliptical top plane (y=2..9, x=10..21)
    cap_rows = {
        2: [(13, 18, kuro[0])],
        3: [(11, 12, kuro[0]), (13, 15, kuro[6]), (16, 18, kuro[5]), (19, 20, kuro[0])],
        4: [(10, 10, kuro[0]), (11, 14, kuro[6]), (15, 18, kuro[5]), (19, 20, kuro[4]), (21, 21, kuro[0])],
        5: [(10, 10, kuro[0]), (11, 14, kuro[5]), (15, 18, kuro[4]), (19, 20, kuro[3]), (21, 21, kuro[0])],
        6: [(10, 10, kuro[0]), (11, 12, kuro[4]), (13, 16, kuro[5]), (17, 19, kuro[3]), (20, 20, kuro[2]), (21, 21, kuro[0])],
        7: [(10, 10, kuro[0]), (11, 14, kuro[3]), (15, 17, kuro[2]), (18, 20, kuro[1]), (21, 21, kuro[0])],
        8: [(11, 12, kuro[0]), (13, 15, kuro[2]), (16, 18, kuro[1]), (19, 20, kuro[0])],
        9: [(13, 18, kuro[0])],
    }
    for y, segs in cap_rows.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # 4. Two flared red pirate cuffs on opposite sides of the post (y=14..23)
    left_cuff = {
        14: [(7, 9, red[0])],
        15: [(6, 6, red[0]), (7, 8, red[5]), (9, 9, red[4]), (10, 12, red[0])],
        16: [(6, 6, red[0]), (7, 8, red[5]), (9, 9, red[3]), (10, 11, red[4]), (12, 12, red[0])],
        17: [(6, 6, red[0]), (7, 8, red[4]), (9, 9, red[2]), (10, 11, red[4]), (12, 12, red[0])],
        18: [(6, 7, red[0]), (8, 8, red[3]), (9, 9, red[2]), (10, 11, red[3]), (12, 12, red[0])],
        19: [(6, 7, red[0]), (8, 8, red[3]), (9, 9, red[1]), (10, 11, red[3]), (12, 12, red[0])],
        20: [(6, 7, red[0]), (8, 8, red[2]), (9, 9, red[1]), (10, 11, red[2]), (12, 12, red[0])],
        21: [(6, 6, red[0]), (7, 8, red[2]), (9, 9, red[1]), (10, 11, red[1]), (12, 12, red[0])],
        22: [(6, 6, red[0]), (7, 8, red[1]), (9, 9, red[1]), (10, 12, red[0])],
        23: [(7, 9, red[0])],
    }
    for y, segs in left_cuff.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    right_cuff = {
        14: [(22, 24, red[0])],
        15: [(19, 21, red[0]), (22, 22, red[3]), (23, 24, red[4]), (25, 25, red[0])],
        16: [(19, 19, red[0]), (20, 21, red[4]), (22, 22, red[2]), (23, 24, red[4]), (25, 25, red[0])],
        17: [(19, 19, red[0]), (20, 21, red[3]), (22, 22, red[2]), (23, 24, red[3]), (25, 25, red[0])],
        18: [(19, 19, red[0]), (20, 21, red[3]), (22, 22, red[1]), (23, 23, red[3]), (24, 25, red[0])],
        19: [(19, 19, red[0]), (20, 21, red[2]), (22, 22, red[1]), (23, 23, red[2]), (24, 25, red[0])],
        20: [(19, 19, red[0]), (20, 21, red[2]), (22, 22, red[1]), (23, 23, red[2]), (24, 25, red[0])],
        21: [(19, 19, red[0]), (20, 21, red[1]), (22, 22, red[1]), (23, 24, red[1]), (25, 25, red[0])],
        22: [(19, 21, red[0]), (22, 24, red[1]), (25, 25, red[0])],
        23: [(22, 24, red[0])],
    }
    for y, segs in right_cuff.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # 5. Two blunt brass coat hooks emerging from the cuffs and curving outward & up
    left_hook = {
        6: [(3, 6, brass[0])],
        7: [(2, 2, brass[0]), (3, 6, brass[5]), (7, 7, brass[0])],
        8: [(1, 1, brass[0]), (2, 4, brass[5]), (5, 7, brass[4]), (8, 8, brass[0])],
        9: [(1, 1, brass[0]), (2, 3, brass[4]), (4, 5, brass[0]), (6, 7, brass[4]), (8, 8, brass[0])],
        10: [(1, 1, brass[0]), (2, 2, brass[5]), (3, 3, brass[3]), (4, 4, brass[0]), (6, 7, brass[3]), (8, 8, brass[0])],
        11: [(1, 1, brass[0]), (2, 2, brass[5]), (3, 3, brass[3]), (4, 4, brass[0]), (6, 8, brass[0])],
        12: [(1, 1, brass[0]), (2, 2, brass[5]), (3, 3, brass[3]), (4, 4, brass[0])],
        13: [(1, 1, brass[0]), (2, 2, brass[4]), (3, 3, brass[3]), (4, 4, brass[0])],
        14: [(1, 1, brass[0]), (2, 2, brass[4]), (3, 3, brass[3]), (4, 4, brass[0])],
        15: [(1, 1, brass[0]), (2, 2, brass[4]), (3, 3, brass[3]), (4, 4, brass[0])],
        16: [(1, 1, brass[0]), (2, 2, brass[4]), (3, 3, brass[2]), (4, 4, brass[0])],
        17: [(1, 1, brass[0]), (2, 2, brass[4]), (3, 3, brass[2]), (4, 4, brass[0])],
        18: [(1, 1, brass[0]), (2, 2, brass[4]), (3, 3, brass[3]), (4, 5, brass[0]), (6, 7, brass[4])],
        19: [(1, 1, brass[0]), (2, 3, brass[4]), (4, 5, brass[3]), (6, 7, brass[3])],
        20: [(1, 1, brass[0]), (2, 3, brass[3]), (4, 6, brass[3]), (7, 7, brass[2])],
        21: [(2, 2, brass[0]), (3, 5, brass[2]), (6, 6, brass[1]), (7, 7, brass[0])],
        22: [(3, 6, brass[0])],
    }
    for y, segs in left_hook.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    right_hook = {
        6: [(25, 28, brass[0])],
        7: [(24, 24, brass[0]), (25, 27, brass[5]), (28, 28, brass[4]), (29, 29, brass[0])],
        8: [(23, 23, brass[0]), (24, 26, brass[4]), (27, 28, brass[4]), (29, 29, brass[3]), (30, 30, brass[0])],
        9: [(23, 23, brass[0]), (24, 25, brass[4]), (26, 27, brass[0]), (28, 28, brass[4]), (29, 29, brass[2]), (30, 30, brass[0])],
        10: [(23, 23, brass[0]), (24, 25, brass[3]), (27, 27, brass[0]), (28, 28, brass[4]), (29, 29, brass[2]), (30, 30, brass[0])],
        11: [(23, 25, brass[0]), (27, 27, brass[0]), (28, 28, brass[4]), (29, 29, brass[2]), (30, 30, brass[0])],
        12: [(27, 27, brass[0]), (28, 28, brass[4]), (29, 29, brass[2]), (30, 30, brass[0])],
        13: [(27, 27, brass[0]), (28, 28, brass[3]), (29, 29, brass[2]), (30, 30, brass[0])],
        14: [(27, 27, brass[0]), (28, 28, brass[3]), (29, 29, brass[2]), (30, 30, brass[0])],
        15: [(27, 27, brass[0]), (28, 28, brass[3]), (29, 29, brass[2]), (30, 30, brass[0])],
        16: [(27, 27, brass[0]), (28, 28, brass[3]), (29, 29, brass[1]), (30, 30, brass[0])],
        17: [(27, 27, brass[0]), (28, 28, brass[3]), (29, 29, brass[1]), (30, 30, brass[0])],
        18: [(24, 25, brass[3]), (26, 27, brass[0]), (28, 28, brass[3]), (29, 29, brass[2]), (30, 30, brass[0])],
        19: [(24, 25, brass[3]), (26, 27, brass[3]), (28, 29, brass[2]), (30, 30, brass[0])],
        20: [(24, 24, brass[2]), (25, 27, brass[2]), (28, 29, brass[1]), (30, 30, brass[0])],
        21: [(24, 24, brass[0]), (25, 25, brass[1]), (26, 28, brass[1]), (29, 29, brass[0])],
        22: [(25, 28, brass[0])],
    }
    for y, segs in right_hook.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    return img


def draw_carved_pineapple_safe():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brass = C["yellow"]
    leaf = C["foliage"]
    steel = C["steel"]
    red = C["red"]
    ink = C["ink"]
    pave = C["pavement"]

    # 1. Opaque contact shadow beneath squat safe
    hline(img, 5, 26, 29, pave[0])
    hline(img, 6, 25, 30, pave[0])
    hline(img, 7, 24, 29, ink[0])
    hline(img, 10, 21, 28, ink[0])

    # 2. Squat brass safe feet (left x=5..10, right x=21..26, y=26..29)
    for y in range(26, 30):
        for x in range(5, 11):
            if y == 29 or x in (5, 10):
                put(img, x, y, brass[0])
            else:
                put(img, x, y, brass[3] if x <= 7 else brass[2])
        for x in range(21, 27):
            if y == 29 or x in (21, 26):
                put(img, x, y, brass[0])
            else:
                put(img, x, y, brass[2] if x <= 23 else brass[1])

    # 3. Squat diamond-cut brass pineapple body (x=3..28, y=8..27)
    body_spans = {
        8: (9, 22),
        9: (7, 24),
        10: (5, 26),
        11: (4, 27),
        12: (4, 27),
        13: (3, 28),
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
        24: (4, 27),
        25: (4, 27),
        26: (6, 25),
        27: (8, 23),
    }
    body_mask = set()
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        is_border = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put(img, x, y, brass[0])
            continue

        on_top_dome = y <= (14 if 9 <= x <= 22 else 13)
        if on_top_dome:
            tier = 2 if x <= 17 else 1
        else:
            if x <= 13 and y <= 21:
                tier = 2
            elif x >= 23 or y >= 25:
                tier = 0
            else:
                tier = 1

        u = (x - 6 + y - 13) % 4
        v = (x - 6 - (y - 13)) % 4
        if u == 0 or v == 0:
            if on_top_dome and x <= 15:
                col = brass[2]
            elif tier == 0:
                col = brass[0]
            else:
                col = brass[1]
        else:
            if (u, v) in ((1, 3), (1, 1)):
                col = brass[5] if tier == 2 else (brass[4] if tier == 1 else brass[3])
            elif (u, v) == (2, 2):
                col = brass[4] if tier == 2 else (brass[3] if tier == 1 else brass[2])
            else:
                col = brass[3] if tier == 2 else (brass[2] if tier == 1 else brass[1])
        put(img, x, y, col)

    # Subtle 3/4 safe front door seam & small brass side hinges (x=7..8)
    for y in (17, 18, 22, 23):
        put(img, 7, y, brass[0])
        put(img, 8, y, brass[4] if y in (17, 22) else brass[2])
    vline(img, 9, 16, 24, brass[1])
    vline(img, 22, 16, 24, brass[0])

    # Drop shadow cast onto brass body by the projecting front dial
    for y in range(17, 25):
        put(img, 21, y, brass[0])
    hline(img, 13, 20, 26, brass[0])

    # 4. Thick round combination dial projecting forward from front (x=11..20, y=14..25)
    hline(img, 13, 18, 14, steel[0])
    put(img, 12, 15, steel[0])
    hline(img, 13, 15, 15, steel[5])
    hline(img, 16, 17, 15, steel[4])
    put(img, 18, 15, steel[2])
    put(img, 19, 15, steel[0])

    put(img, 11, 16, steel[0])
    put(img, 12, 16, steel[5])
    hline(img, 13, 18, 16, steel[3])
    put(img, 19, 16, steel[2])
    put(img, 20, 16, steel[0])

    dial_rows = {
        17: [
            (11, 11, steel[0]), (12, 12, steel[4]), (13, 13, steel[2]),
            (14, 14, steel[6]), (15, 15, red[4]), (16, 16, steel[6]),
            (17, 18, steel[2]), (19, 19, steel[1]), (20, 20, steel[0]),
        ],
        18: [
            (11, 11, steel[0]), (12, 12, steel[6]), (13, 13, steel[2]),
            (14, 17, steel[1]), (18, 18, steel[2]), (19, 19, steel[5]), (20, 20, steel[0]),
        ],
        19: [
            (11, 11, steel[0]), (12, 12, steel[2]), (13, 13, steel[1]),
            (14, 14, steel[5]), (15, 15, steel[6]), (16, 16, steel[5]), (17, 17, steel[3]),
            (18, 18, steel[1]), (19, 19, steel[2]), (20, 20, steel[0]),
        ],
        20: [
            (11, 11, steel[0]), (12, 12, steel[6]), (13, 13, steel[1]),
            (14, 14, steel[6]), (15, 15, steel[5]), (16, 16, steel[4]), (17, 17, steel[2]),
            (18, 18, steel[1]), (19, 19, steel[5]), (20, 20, steel[0]),
        ],
        21: [
            (11, 11, steel[0]), (12, 12, steel[2]), (13, 13, steel[1]),
            (14, 15, steel[4]), (16, 16, steel[3]), (17, 17, steel[1]),
            (18, 18, steel[0]), (19, 19, steel[1]), (20, 20, steel[0]),
        ],
        22: [
            (11, 11, steel[0]), (12, 12, steel[5]), (13, 13, steel[2]),
            (14, 15, steel[2]), (16, 16, steel[1]), (17, 17, steel[0]),
            (18, 18, steel[1]), (19, 19, steel[4]), (20, 20, steel[0]),
        ],
        23: [
            (11, 11, steel[0]), (12, 12, steel[1]), (13, 13, steel[2]),
            (14, 17, steel[0]), (18, 19, steel[1]), (20, 20, steel[0]),
        ],
        24: [
            (12, 12, steel[0]), (13, 13, steel[2]), (14, 14, steel[5]),
            (15, 16, steel[1]), (17, 17, steel[4]), (18, 18, steel[1]), (19, 19, steel[0]),
        ],
        25: [(13, 18, steel[0])],
    }
    for y, segs in dial_rows.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # 5. Leafy green pineapple crown viewed in 3/4 rosette perspective (y=1..12, x=5..26)
    hline(img, 9, 22, 11, brass[1])
    hline(img, 12, 19, 12, brass[1])

    crown_rows = {
        1: [(12, 14, leaf[0]), (17, 19, leaf[0])],
        2: [
            (8, 10, leaf[0]), (12, 12, leaf[0]), (13, 13, leaf[6]), (14, 14, leaf[5]), (15, 15, leaf[0]),
            (16, 16, leaf[0]), (17, 17, leaf[5]), (18, 18, leaf[4]), (19, 19, leaf[0]), (21, 23, leaf[0]),
        ],
        3: [
            (8, 8, leaf[0]), (9, 10, leaf[6]), (11, 11, leaf[0]), (12, 12, leaf[5]), (13, 14, leaf[4]),
            (15, 16, leaf[1]), (17, 18, leaf[4]), (19, 19, leaf[3]), (20, 20, leaf[0]),
            (21, 22, leaf[5]), (23, 23, leaf[0]),
        ],
        4: [
            (6, 7, leaf[0]), (8, 8, leaf[0]), (9, 10, leaf[5]), (11, 12, leaf[4]), (13, 14, leaf[3]),
            (15, 16, leaf[2]), (17, 18, leaf[3]), (19, 20, leaf[3]), (21, 22, leaf[4]),
            (23, 23, leaf[0]), (24, 25, leaf[0]),
        ],
        5: [
            (5, 5, leaf[0]), (6, 8, leaf[6]), (9, 10, leaf[4]), (11, 12, leaf[3]), (13, 14, leaf[5]),
            (15, 16, leaf[4]), (17, 18, leaf[5]), (19, 20, leaf[2]), (21, 22, leaf[3]),
            (23, 25, leaf[5]), (26, 26, leaf[0]),
        ],
        6: [
            (5, 6, leaf[0]), (7, 9, leaf[5]), (10, 11, leaf[3]), (12, 13, leaf[2]), (14, 17, leaf[5]),
            (18, 19, leaf[2]), (20, 21, leaf[3]), (22, 24, leaf[4]), (25, 26, leaf[0]),
        ],
        7: [
            (7, 8, leaf[0]), (9, 11, leaf[5]), (12, 13, leaf[3]), (14, 17, leaf[4]),
            (18, 19, leaf[2]), (20, 22, leaf[4]), (23, 24, leaf[0]),
        ],
        8: [
            (6, 7, leaf[0]), (8, 10, leaf[6]), (11, 12, leaf[4]), (13, 13, leaf[1]),
            (14, 16, leaf[6]), (17, 17, leaf[5]), (18, 18, leaf[1]),
            (19, 20, leaf[3]), (21, 23, leaf[5]), (24, 25, leaf[0]),
        ],
        9: [
            (6, 6, leaf[0]), (7, 9, leaf[5]), (10, 12, leaf[3]), (13, 13, leaf[0]),
            (14, 16, leaf[5]), (17, 17, leaf[4]), (18, 18, leaf[0]),
            (19, 21, leaf[3]), (22, 24, leaf[4]), (25, 25, leaf[0]),
        ],
        10: [
            (7, 11, leaf[0]), (12, 13, leaf[0]), (14, 15, leaf[5]), (16, 17, leaf[4]),
            (18, 19, leaf[0]), (20, 24, leaf[0]),
        ],
        11: [(14, 14, leaf[0]), (15, 16, leaf[4]), (17, 17, leaf[0])],
        12: [(15, 16, leaf[0])],
    }
    for y, segs in crown_rows.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    return img


def draw_rum_jug_demijohn_carton():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = C["wood"]
    amber = C["orange"]
    yellow = C["yellow"]
    white = C["white"]
    cream = C["cream"]
    steel = C["steel"]
    ink = C["ink"]
    pave = C["pavement"]

    # 1. Soft opaque contact shadow under the wooden carrier
    hline(img, 4, 27, 30, pave[0])
    hline(img, 5, 9, 30, ink[0])
    hline(img, 22, 26, 30, ink[0])
    hline(img, 9, 22, 29, ink[0])
    put(img, 28, 29, pave[0])

    # 2. Back rim and receding 3/4 side top rails of the low wooden carrier (y=13..16)
    hline(img, 4, 7, 13, wood[0])
    for y in (14, 15, 16):
        put(img, 3, y, wood[0])
        put(img, 4, y, wood[6])
        put(img, 5, y, wood[5])
        put(img, 6, y, wood[0])
        put(img, 7, y, wood[1])

    hline(img, 24, 27, 13, wood[0])
    for y in (14, 15, 16):
        put(img, 24, y, wood[1])
        put(img, 25, y, wood[0])
        put(img, 26, y, wood[5])
        put(img, 27, y, wood[4])
        put(img, 28, y, wood[0])

    # 3. Broad amber rum jug body, neck, cork, and two large glass loop handles
    jug_spans = {
        8: (11, 20),
        9: (9, 22),
        10: (8, 23),
        11: (7, 24),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
    }
    for y, (x0, x1) in jug_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 9 and x in (9, 10, 21, 22)) or (y == 10 and x in (8, 23)) or (y == 11 and x in (7, 24)):
                col = amber[0]
            else:
                dist = math.hypot((x - 11.5) * 0.85, (y - 11.5) * 1.15)
                if dist < 3.0:
                    col = amber[5]
                elif dist < 6.0:
                    col = amber[4]
                elif dist < 9.2:
                    col = amber[3]
                elif x <= 22:
                    col = amber[2]
                else:
                    col = amber[1]
            put(img, x, y, col)

    hline(img, 12, 18, 12, amber[4])
    vline(img, 23, 12, 16, amber[2])
    for gx, gy in [(10, 10), (11, 10), (9, 11), (10, 11), (9, 12)]:
        put(img, gx, gy, white[6])
    for gx, gy in [(12, 10), (11, 11), (10, 12), (8, 14)]:
        put(img, gx, gy, yellow[5])

    # Rolled glass bottle lip & neck (x=11..20, y=5..8)
    neck_rows = {
        5: [(11, 12, amber[0]), (19, 20, amber[0])],
        6: [(11, 11, amber[0]), (12, 13, amber[5]), (14, 17, cream[0]), (18, 19, amber[3]), (20, 20, amber[0])],
        7: [(11, 11, amber[0]), (12, 14, yellow[5]), (15, 17, amber[4]), (18, 19, amber[2]), (20, 20, amber[0])],
        8: [(11, 11, amber[0]), (12, 14, amber[3]), (15, 17, amber[2]), (18, 19, amber[1]), (20, 20, amber[0])],
    }
    for y, segs in neck_rows.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # Cork stopper with visible 3/4 oval top plane (x=13..18, y=2..6)
    cork_rows = {
        2: [(14, 17, cream[0])],
        3: [(13, 13, cream[0]), (14, 15, cream[5]), (16, 17, cream[4]), (18, 18, cream[0])],
        4: [(13, 13, cream[0]), (14, 15, cream[4]), (16, 17, cream[3]), (18, 18, cream[0])],
        5: [(13, 13, cream[0]), (14, 14, cream[3]), (15, 16, cream[2]), (17, 17, cream[1]), (18, 18, cream[0])],
    }
    for y, segs in cork_rows.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # Two large glass loop handles rising high above the rails on either side of the cork
    left_handle = {
        4: [(6, 9, amber[0])],
        5: [(5, 5, amber[0]), (6, 6, white[6]), (7, 8, yellow[5]), (9, 10, amber[5])],
        6: [(4, 4, amber[0]), (5, 5, amber[5]), (6, 9, amber[0]), (10, 10, amber[4])],
        7: [(3, 3, amber[0]), (4, 4, yellow[5]), (5, 5, amber[0])],
        8: [(3, 3, amber[0]), (4, 4, amber[5]), (5, 5, amber[0])],
        9: [(3, 3, amber[0]), (4, 4, amber[4]), (5, 5, amber[0])],
        10: [(3, 3, amber[0]), (4, 5, amber[4]), (6, 7, amber[0])],
        11: [(4, 4, amber[0]), (5, 6, amber[3])],
        12: [(5, 5, amber[0])],
    }
    for y, segs in left_handle.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    right_handle = {
        4: [(22, 25, amber[0])],
        5: [(21, 22, amber[4]), (23, 24, amber[5]), (25, 25, yellow[5]), (26, 26, amber[0])],
        6: [(21, 21, amber[3]), (22, 25, amber[0]), (26, 26, amber[4]), (27, 27, amber[0])],
        7: [(26, 26, amber[0]), (27, 27, amber[4]), (28, 28, amber[0])],
        8: [(26, 26, amber[0]), (27, 27, amber[4]), (28, 28, amber[0])],
        9: [(26, 26, amber[0]), (27, 27, amber[3]), (28, 28, amber[0])],
        10: [(24, 25, amber[0]), (26, 27, amber[3]), (28, 28, amber[0])],
        11: [(25, 26, amber[2]), (27, 27, amber[0])],
        12: [(26, 26, amber[0])],
    }
    for y, segs in right_handle.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, y, col)

    # 4. Low X-braced wooden carrier front rail, corner posts, bottom sill, and X-brace (x=3..28, y=17..29)
    put(img, 3, 17, wood[0])
    hline(img, 4, 5, 17, wood[6])
    hline(img, 6, 25, 17, wood[0])
    hline(img, 26, 27, 17, wood[5])
    put(img, 28, 17, wood[0])

    put(img, 3, 18, wood[0])
    hline(img, 4, 13, 18, wood[6])
    hline(img, 14, 22, 18, wood[5])
    hline(img, 23, 27, 18, wood[4])
    put(img, 28, 18, wood[0])

    put(img, 3, 19, wood[0])
    hline(img, 4, 15, 19, wood[4])
    hline(img, 16, 27, 19, wood[3])
    put(img, 28, 19, wood[0])
    put(img, 5, 19, steel[4])
    put(img, 26, 19, steel[3])

    for y in range(20, 27):
        put(img, 3, y, wood[0])
        put(img, 4, y, wood[5])
        put(img, 5, y, wood[3])
        put(img, 6, y, wood[0])

        put(img, 25, y, wood[0])
        put(img, 26, y, wood[3])
        put(img, 27, y, wood[2])
        put(img, 28, y, wood[0])

    for y in range(20, 27):
        for x in range(7, 25):
            if x in (7, 24):
                col = wood[1] if y > 20 else wood[0]
            elif x == 8 or x == 23:
                col = amber[0]
            elif y == 20:
                col = amber[2] if x <= 16 else amber[1]
            elif x <= 13:
                col = amber[3]
            elif x <= 18:
                col = amber[2]
            else:
                col = amber[1]
            put(img, x, y, col)

    slat_slash = set()
    slat_backslash = set()
    for x in range(7, 25):
        step = (x - 7) // 3
        yb = 20 + step
        ys = 25 - step
        slat_backslash.add((x, yb))
        slat_backslash.add((x, yb + 1))
        slat_slash.add((x, ys))
        slat_slash.add((x, ys + 1))

    all_slats = slat_backslash | slat_slash
    for (x, y) in all_slats:
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nx, ny = x + dx, y + dy
            if 7 <= nx <= 24 and 20 <= ny <= 26 and (nx, ny) not in all_slats:
                put(img, nx, ny, wood[0])

    for x in range(7, 25):
        step = (x - 7) // 3
        ys = 25 - step
        put(img, x, ys, wood[5] if x <= 16 else wood[4])
        put(img, x, ys + 1, wood[3] if x <= 16 else wood[2])

    for x in range(7, 25):
        step = (x - 7) // 3
        yb = 20 + step
        put(img, x, yb, wood[6] if x <= 14 else wood[5])
        put(img, x, yb + 1, wood[4] if x <= 14 else wood[3])
        if 13 <= x <= 18 and (x, yb + 2) in slat_slash:
            put(img, x, yb + 2, wood[1])

    # Bottom horizontal sill rail & short corner skid feet (y=27..29)
    put(img, 3, 27, wood[0])
    hline(img, 4, 6, 27, wood[4])
    hline(img, 7, 16, 27, wood[5])
    hline(img, 17, 24, 27, wood[4])
    hline(img, 25, 27, 27, wood[3])
    put(img, 28, 27, wood[0])

    put(img, 3, 28, wood[0])
    hline(img, 4, 8, 28, wood[3])
    hline(img, 9, 22, 28, wood[0])
    hline(img, 23, 27, 28, wood[2])
    put(img, 28, 28, wood[0])
    put(img, 5, 28, steel[3])
    put(img, 26, 28, steel[2])

    hline(img, 3, 8, 29, wood[0])
    hline(img, 23, 28, 29, wood[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-hook-coat-tree", (32, 48), draw_pirate_hook_coat_tree()),
        ("fa-carved-pineapple-safe", (32, 32), draw_carved_pineapple_safe()),
        ("fa-rum-jug-demijohn-carton", (32, 32), draw_rum_jug_demijohn_carton()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()