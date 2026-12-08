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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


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


def draw_wax_brick_shell(img, x1, y1, x2, y2, outline_col, fill_col):
    fill_rect(img, x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill_col)
    hline(img, x1 + 1, x2 - 1, y1, outline_col)
    hline(img, x1 + 1, x2 - 1, y2, outline_col)
    vline(img, x1, y1 + 1, y2 - 1, outline_col)
    vline(img, x2, y1 + 1, y2 - 1, outline_col)


def make_wax_cake_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    Y = RAMPS["yellow"]
    O = RAMPS["orange"]
    S = RAMPS["asphalt"]

    # Ground contact shadow
    hline(img, 3, 16, 15, S[1])
    hline(img, 5, 14, 15, S[0])
    put(img, 2, 14, S[1])
    put(img, 17, 14, S[1])
    hline(img, 18, 28, 14, S[1])
    hline(img, 20, 26, 14, S[0])
    put(img, 29, 13, S[1])

    # Brick 1: Back-right wax brick (x=15..30, y=5..13)
    draw_wax_brick_shell(img, 15, 5, 30, 13, Y[0], Y[2])
    # Top plane (y=6..8)
    fill_rect(img, 16, 6, 24, 8, Y[1])
    fill_rect(img, 24, 6, 28, 7, Y[3])
    put(img, 25, 6, Y[4])
    put(img, 26, 6, Y[4])
    vline(img, 29, 6, 8, Y[2])
    hline(img, 24, 27, 8, Y[4])
    put(img, 28, 8, Y[3])
    # Front face (y=9..12)
    fill_rect(img, 16, 9, 23, 10, Y[1])
    fill_rect(img, 16, 11, 23, 12, Y[2])
    fill_rect(img, 24, 9, 26, 10, Y[3])
    fill_rect(img, 27, 9, 28, 11, Y[2])
    put(img, 25, 11, O[3])
    put(img, 27, 10, O[3])
    put(img, 23, 10, O[2])
    hline(img, 24, 28, 12, Y[1])
    vline(img, 29, 9, 12, Y[1])

    # Brick 2: Front-left wax brick (x=1..17, y=6..14)
    draw_wax_brick_shell(img, 1, 6, 17, 14, Y[0], Y[2])
    # Top plane (y=7..9)
    fill_rect(img, 2, 7, 7, 8, Y[4])
    hline(img, 2, 5, 7, Y[5])
    hline(img, 2, 6, 9, Y[5])
    put(img, 7, 9, Y[4])
    fill_rect(img, 8, 7, 15, 9, Y[1])
    vline(img, 7, 7, 8, Y[3])
    vline(img, 16, 7, 9, Y[2])
    # Front face (y=10..13)
    fill_rect(img, 2, 10, 3, 11, Y[4])
    fill_rect(img, 2, 12, 3, 13, Y[3])
    fill_rect(img, 4, 10, 7, 11, Y[3])
    fill_rect(img, 4, 12, 14, 13, Y[2])
    hline(img, 8, 15, 10, Y[1])
    hline(img, 8, 14, 11, O[2])
    put(img, 8, 11, Y[3])
    put(img, 5, 11, O[3])
    put(img, 7, 12, O[3])
    put(img, 14, 12, Y[3])
    vline(img, 15, 11, 13, Y[1])
    vline(img, 16, 10, 13, Y[1])
    hline(img, 5, 15, 13, Y[1])
    hline(img, 4, 7, 13, Y[2])

    # Brick 3: Top staggered wax brick (x=7..24, y=1..10)
    draw_wax_brick_shell(img, 7, 1, 24, 10, Y[0], Y[3])
    # Top plane (y=2..5)
    fill_rect(img, 8, 2, 19, 4, Y[4])
    fill_rect(img, 20, 2, 23, 4, Y[3])
    hline(img, 8, 12, 2, Y[5])
    put(img, 8, 3, Y[5])
    put(img, 9, 3, Y[5])
    hline(img, 8, 18, 5, Y[5])
    hline(img, 19, 21, 5, Y[4])
    hline(img, 22, 23, 5, Y[3])

    # Thumb-sized concave hollow in top brick (x=13..19, y=2..4)
    put(img, 14, 2, Y[1])
    put(img, 15, 2, Y[1])
    put(img, 16, 2, O[2])
    put(img, 17, 2, Y[2])
    put(img, 18, 2, Y[3])

    put(img, 13, 3, Y[2])
    put(img, 14, 3, Y[1])
    put(img, 15, 3, O[2])
    put(img, 16, 3, O[3])
    put(img, 17, 3, Y[3])
    put(img, 18, 3, Y[4])
    put(img, 19, 3, Y[5])

    put(img, 14, 4, Y[2])
    put(img, 15, 4, O[3])
    put(img, 16, 4, Y[3])
    put(img, 17, 4, Y[4])
    put(img, 18, 4, Y[5])
    put(img, 19, 4, Y[5])

    # Front face of top brick (y=6..9)
    fill_rect(img, 8, 6, 8, 7, Y[4])
    fill_rect(img, 8, 8, 8, 9, Y[3])
    fill_rect(img, 9, 6, 18, 7, Y[3])
    hline(img, 9, 15, 8, O[3])
    hline(img, 16, 18, 8, Y[2])
    hline(img, 9, 18, 9, Y[2])
    fill_rect(img, 19, 6, 21, 8, Y[2])
    hline(img, 19, 21, 9, Y[1])
    fill_rect(img, 22, 6, 23, 9, Y[1])
    put(img, 22, 6, Y[2])

    # Soft drips folded over top brick's front edge
    # Drip fold 1 (x=10..13, y=5..12)
    hline(img, 10, 12, 5, Y[5])
    put(img, 10, 6, Y[5])
    put(img, 11, 6, Y[4])
    put(img, 12, 6, Y[4])
    put(img, 13, 6, O[2])
    put(img, 10, 7, Y[4])
    put(img, 11, 7, Y[4])
    put(img, 12, 7, Y[3])
    put(img, 13, 7, Y[1])
    put(img, 10, 8, Y[4])
    put(img, 11, 8, Y[3])
    put(img, 12, 8, O[3])
    put(img, 13, 8, Y[1])
    put(img, 10, 9, O[2])
    put(img, 11, 9, Y[4])
    put(img, 12, 9, Y[3])
    put(img, 13, 9, Y[1])
    put(img, 10, 10, Y[0])
    put(img, 11, 10, Y[4])
    put(img, 12, 10, Y[2])
    put(img, 13, 10, Y[0])
    put(img, 10, 11, Y[0])
    put(img, 11, 11, Y[3])
    put(img, 12, 11, Y[1])
    put(img, 13, 11, Y[0])
    put(img, 11, 12, Y[0])
    put(img, 12, 12, Y[0])

    # Drip fold 2 (x=14..16, y=5..10)
    put(img, 14, 5, Y[5])
    put(img, 15, 5, Y[4])
    put(img, 14, 6, Y[4])
    put(img, 15, 6, Y[3])
    put(img, 16, 6, O[2])
    put(img, 14, 7, Y[4])
    put(img, 15, 7, Y[3])
    put(img, 16, 7, Y[1])
    put(img, 14, 8, Y[3])
    put(img, 15, 8, Y[2])
    put(img, 16, 8, Y[1])
    put(img, 14, 9, Y[2])
    put(img, 15, 9, Y[1])
    put(img, 14, 10, Y[0])
    put(img, 15, 10, Y[0])

    # Drip fold 3 (x=18..21, y=5..11)
    put(img, 19, 5, Y[4])
    put(img, 20, 5, Y[4])
    put(img, 18, 6, O[2])
    put(img, 19, 6, Y[5])
    put(img, 20, 6, Y[3])
    put(img, 21, 6, Y[1])
    put(img, 18, 7, O[2])
    put(img, 19, 7, Y[4])
    put(img, 20, 7, O[3])
    put(img, 21, 7, Y[1])
    put(img, 19, 8, Y[3])
    put(img, 20, 8, Y[2])
    put(img, 21, 8, Y[1])
    put(img, 18, 9, Y[0])
    put(img, 19, 9, Y[4])
    put(img, 20, 9, Y[2])
    put(img, 21, 9, Y[0])
    put(img, 18, 10, Y[0])
    put(img, 19, 10, Y[2])
    put(img, 20, 10, Y[1])
    put(img, 21, 10, Y[0])
    put(img, 19, 11, Y[0])
    put(img, 20, 11, Y[0])

    return img


def make_salt_evaporation_pan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    CU = RAMPS["orange"]
    BR = RAMPS["brick"]
    W = RAMPS["white"]
    INK = RAMPS["ink"]
    PK = RAMPS["pink"]
    CON = RAMPS["concrete"]
    NV = RAMPS["navy"]
    S = RAMPS["asphalt"]

    # Ground contact shadow
    hline(img, 4, 27, 15, S[1])
    hline(img, 7, 24, 15, S[0])
    put(img, 3, 14, S[1])
    put(img, 28, 14, S[1])

    # Row-by-row horizontal span of the square copper pan with 4 flared corners
    spans = {
        0: [(1, 3), (28, 30)],
        1: [(1, 30)],
        2: [(1, 30)],
        3: [(2, 29)],
        4: [(3, 28)],
        5: [(3, 28)],
        6: [(3, 28)],
        7: [(2, 29)],
        8: [(1, 30)],
        9: [(0, 31)],
        10: [(0, 31)],
        11: [(1, 30)],
        12: [(2, 29)],
        13: [(3, 28)],
        14: [(4, 27)],
    }

    # Base copper fill and perimeter outline (CU[0])
    mask = set()
    for y, segs in spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_edge = True
                break
        put(img, x, y, CU[0] if is_edge else CU[2])

    # Back rim and flared back corner ears (y=1..3)
    put(img, 2, 1, CU[5])
    put(img, 3, 1, CU[4])
    put(img, 4, 1, CU[0])
    put(img, 27, 1, CU[0])
    put(img, 28, 1, CU[3])
    put(img, 29, 1, CU[4])

    put(img, 2, 2, CU[4])
    put(img, 3, 2, CU[3])
    put(img, 4, 2, CU[1])
    hline(img, 5, 16, 2, CU[4])
    hline(img, 17, 26, 2, CU[3])
    put(img, 27, 2, CU[2])
    put(img, 28, 2, CU[3])
    put(img, 29, 2, CU[2])

    # Side rims & inner copper bevels (y=3..9)
    put(img, 3, 3, CU[4])
    put(img, 4, 3, CU[1])
    hline(img, 5, 16, 3, CU[1])
    hline(img, 17, 26, 3, CU[2])
    put(img, 27, 3, CU[3])
    put(img, 28, 3, CU[2])

    for y in (4, 5, 6):
        put(img, 4, y, CU[4] if y < 6 else CU[3])
        put(img, 27, y, CU[3] if y < 6 else CU[2])

    # Front flared corner ears (y=7..10)
    put(img, 3, 7, CU[4])
    put(img, 4, 7, CU[1])
    put(img, 27, 7, CU[3])
    put(img, 28, 7, CU[2])

    put(img, 2, 8, CU[5])
    put(img, 3, 8, CU[4])
    put(img, 28, 8, CU[3])
    put(img, 29, 8, CU[2])

    put(img, 1, 9, CU[5])
    put(img, 2, 9, CU[4])
    put(img, 3, 9, CU[3])
    put(img, 28, 9, CU[3])
    put(img, 29, 9, CU[4])
    put(img, 30, 9, CU[2])

    # White salt crust filling pan center/back (x=5..26, y=3..7)
    fill_rect(img, 5, 4, 26, 6, W[4])
    hline(img, 8, 23, 3, W[3])
    hline(img, 10, 19, 3, W[5])
    # Damp salt border along side copper walls
    vline(img, 5, 4, 6, W[2])
    vline(img, 26, 4, 6, W[2])
    put(img, 6, 4, W[3])
    put(img, 25, 6, W[2])

    # Crystalline salt ridges and sparkles (top-left lit facets)
    for sx, sy in ((8, 4), (9, 4), (10, 4), (13, 4), (14, 4), (18, 4), (19, 4), (22, 4),
                   (7, 5), (8, 5), (12, 5), (15, 5), (16, 5), (20, 5), (23, 5),
                   (9, 6), (10, 6), (14, 6), (15, 6), (19, 6), (21, 6)):
        put(img, sx, sy, W[5])
    for sx, sy in ((9, 4), (14, 4), (19, 4), (8, 5), (15, 5), (20, 5), (10, 6), (16, 5), (22, 5)):
        put(img, sx, sy, W[6])
    for sx, sy in ((11, 4), (16, 4), (21, 4), (10, 5), (11, 5), (17, 5), (24, 5),
                   (7, 6), (12, 6), (13, 6), (18, 6), (23, 6), (24, 6)):
        put(img, sx, sy, W[3])
    for sx, sy in ((11, 5), (17, 6), (24, 6)):
        put(img, sx, sy, W[2])

    # Strip of violet brine visible along the low front rim (y=7..9, x=4..27)
    # y=7: ragged crystalline salt crust shoreline meeting violet brine
    hline(img, 4, 27, 7, PK[1])
    for x in (4, 5, 11, 12, 18, 25, 26, 27):
        put(img, x, 7, INK[2])
    for x, col in ((6, W[2]), (9, W[4]), (10, W[5]), (14, W[3]), (15, W[5]),
                   (16, W[2]), (20, W[4]), (21, W[3]), (23, W[2])):
        put(img, x, 7, col)

    # y=8: main glistening violet brine strip
    hline(img, 4, 27, 8, PK[1])
    for x in (4, 5, 13, 14, 22, 26, 27):
        put(img, x, 8, INK[2])
    for x in (6, 12, 17, 23, 25):
        put(img, x, 8, CON[1])
    for x in (7, 11, 16, 18, 24):
        put(img, x, 8, PK[2])
    # Liquid meniscus glints on the violet brine
    put(img, 8, 8, PK[3])
    put(img, 9, 8, NV[5])
    put(img, 10, 8, PK[3])
    put(img, 19, 8, PK[3])
    put(img, 20, 8, NV[5])

    # y=9: deep violet shadow tucked behind the low front copper rim
    hline(img, 4, 27, 9, INK[2])
    for x in (4, 5, 6, 14, 15, 24, 25, 26, 27):
        put(img, x, 9, INK[1])
    for x in (8, 9, 18, 19, 21):
        put(img, x, 9, PK[1])

    # Low front copper rim top lip (y=10)
    put(img, 1, 10, CU[4])
    put(img, 2, 10, CU[5])
    hline(img, 3, 15, 10, CU[5])
    hline(img, 16, 24, 10, CU[4])
    hline(img, 25, 29, 10, CU[3])
    put(img, 30, 10, CU[2])
    for x in (7, 13, 20):
        put(img, x, 10, CU[4])

    # Shallow hammered copper front wall & tapered corner flare gussets (y=11..13)
    # y=11
    put(img, 2, 11, CU[4])
    put(img, 3, 11, CU[4])
    hline(img, 4, 15, 11, CU[3])
    hline(img, 16, 25, 11, CU[2])
    hline(img, 26, 29, 11, CU[1])
    for x in (6, 11, 17):
        put(img, x, 11, BR[4])
    put(img, 8, 11, CU[4])
    put(img, 14, 11, CU[4])

    # y=12
    put(img, 3, 12, CU[3])
    put(img, 4, 12, CU[3])
    hline(img, 5, 13, 12, CU[2])
    hline(img, 14, 23, 12, BR[4])
    hline(img, 24, 28, 12, CU[1])
    for x in (9, 16, 21):
        put(img, x, 12, CU[1])
    put(img, 6, 12, CU[3])

    # y=13
    hline(img, 4, 11, 13, CU[2])
    hline(img, 12, 22, 13, CU[1])
    hline(img, 23, 27, 13, BR[2])
    put(img, 5, 13, CU[3])

    return img


def draw_sieve(img, cx, cy_top, cy_bot, rx, ry_top, ry_bot, powder_ramp, cut_dx, cut_dy, seam_x):
    W = RAMPS["cedar"]
    K = RAMPS["kuro"]

    rx_in = rx - 1.8
    ry_in = ry_top - 1.15
    mesh_drop = 1.65

    def in_top(x, y):
        return ((x - cx) / rx) ** 2 + ((y - cy_top) / ry_top) ** 2 <= 1.0

    def in_bot(x, y):
        return ((x - cx) / rx) ** 2 + ((y - cy_bot) / ry_bot) ** 2 <= 1.0

    def in_sil(x, y):
        return in_top(x, y) or in_bot(x, y) or (abs(x - cx) <= rx and cy_top <= y <= cy_bot)

    def in_inner(x, y):
        return ((x - cx) / rx_in) ** 2 + ((y - cy_top) / ry_in) ** 2 <= 1.0

    def in_mesh_floor(x, y):
        return in_inner(x, y) and (
            ((x - cx) / rx_in) ** 2 + ((y - (cy_top + mesh_drop)) / ry_in) ** 2 <= 1.0
        )

    def in_powder_cut(x, y):
        return (
            ((x - (cx + cut_dx)) / (rx_in * 0.90)) ** 2
            + ((y - (cy_top + cut_dy)) / (ry_in * 0.94)) ** 2
            <= 1.0
        )

    sil_pixels = set()
    for y in range(img.height):
        for x in range(img.width):
            if in_sil(x, y):
                sil_pixels.add((x, y))

    for (x, y) in sil_pixels:
        # Outer silhouette outline
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in sil_pixels:
                is_outline = True
                break
        if is_outline:
            put(img, x, y, W[0])
            continue

        nx = (x - cx) / rx  # -1.0 (left) to +1.0 (right)

        if in_inner(x, y):
            if not in_mesh_floor(x, y):
                # Inner back wooden wall of hoop (top-left light shadows left inside, lights right inside)
                if nx < -0.25:
                    col = W[1]
                elif nx < 0.25:
                    col = W[2]
                elif nx < 0.65:
                    col = W[3]
                else:
                    col = W[4]
                put(img, x, y, col)
            else:
                # Sieve mesh floor or colored powder crescent along front rim
                if not in_powder_cut(x, y):
                    # Colored powder crescent
                    on_back_lip = in_powder_cut(x, y - 1)
                    near_front_rim = not in_inner(x, y + 1)
                    if near_front_rim and nx > 0.35:
                        col = powder_ramp[2]
                    elif on_back_lip:
                        if (x + y) % 3 == 0:
                            col = powder_ramp[2]
                        else:
                            col = powder_ramp[4] if nx < 0.2 else powder_ramp[3]
                    else:
                        if nx < -0.2:
                            col = powder_ramp[5] if (x + y) % 2 == 0 else powder_ramp[4]
                        elif nx < 0.3:
                            col = powder_ramp[5] if not near_front_rim else powder_ramp[4]
                        elif nx < 0.65:
                            col = powder_ramp[3]
                        else:
                            col = powder_ramp[2]
                    put(img, x, y, col)
                else:
                    # Dark woven wire mesh
                    under_wall_shadow = not in_mesh_floor(x, y - 1) and nx < 0.2
                    if under_wall_shadow:
                        col = K[0] if (x + y) % 2 == 0 else K[2]
                    else:
                        if (x + y) % 2 == 0:
                            col = K[1]
                        else:
                            col = K[4] if nx < 0.15 else K[3]
                    put(img, x, y, col)
        elif in_top(x, y):
            # Upward-facing wooden rim ring
            is_front_rim = y > cy_top
            if is_front_rim:
                if nx < -0.55:
                    col = W[5]
                elif nx < 0.15:
                    col = W[6]
                elif nx < 0.60:
                    col = W[5]
                else:
                    col = W[4]
                # Crisp inner edge definition behind front rim
                if in_inner(x, y - 1) and y - 1 > cy_top + 1.5 and nx > 0.25:
                    col = W[4]
            else:
                if nx < -0.2:
                    col = W[5]
                elif nx < 0.4:
                    col = W[4]
                else:
                    col = W[3]
            put(img, x, y, col)
        else:
            # Cylindrical front exterior beechwood hoop wall
            if nx < -0.68:
                col = W[3]
            elif nx < -0.25:
                col = W[5]
            elif nx < 0.20:
                col = W[4]
            elif nx < 0.58:
                col = W[3]
            elif nx < 0.82:
                col = W[2]
            else:
                col = W[1]

            # Subtle horizontal bentwood grain & lower hoop reinforcing band
            if (x + y * 3) % 7 == 0 and -0.5 < nx < 0.5:
                col = W[3] if col == W[4] else (W[4] if col == W[5] else col)
            if not in_sil(x, y + 2) and in_sil(x, y + 1):
                if col == W[5]:
                    col = W[4]
                elif col == W[4]:
                    col = W[3]
                elif col == W[3]:
                    col = W[2]

            # Bentwood vertical lap-joint seam and pegs
            if x == seam_x:
                col = W[1]
            elif x == seam_x + 1:
                col = W[5] if nx < 0.35 else W[4]
            elif x == seam_x + 2 and (y - int(cy_top)) % 2 == 1:
                col = W[0]

            put(img, x, y, col)

    return sil_pixels


def apply_nesting_shadow(img, upper_sil, lower_powder_ramp, cx_upper):
    K = RAMPS["kuro"]
    kuro_set = set(K)
    p_set = set(lower_powder_ramp)
    for (x, y) in upper_sil:
        ny = y + 1
        if (x, ny) not in upper_sil and 0 <= ny < img.height:
            cur = img.getpixel((x, ny))
            if cur in p_set:
                # Soft cast shadow shifted toward bottom-right per top-left lighting
                put(img, x, ny, lower_powder_ramp[1] if x >= cx_upper - 1 else lower_powder_ramp[2])
            elif cur in kuro_set:
                put(img, x, ny, K[0])


def make_powder_sieve_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    S = RAMPS["asphalt"]

    # Soft grounded contact shadow beneath bottom sieve
    hline(img, 8, 23, 30, S[1])
    hline(img, 11, 20, 30, S[0])
    hline(img, 6, 9, 29, S[1])
    hline(img, 22, 25, 29, S[1])

    # 1. Bottom beechwood sieve (Verdigris teal powder crescent at front rim)
    draw_sieve(
        img,
        cx=16.0,
        cy_top=20.0,
        cy_bot=25.0,
        rx=12.5,
        ry_top=4.6,
        ry_bot=4.3,
        powder_ramp=RAMPS["teal"],
        cut_dx=-1.6,
        cut_dy=-2.3,
        seam_x=21,
    )

    # 2. Middle beechwood sieve offset back-left (Cinnabar red powder crescent at front rim)
    mid_sil = draw_sieve(
        img,
        cx=13.0,
        cy_top=12.8,
        cy_bot=17.4,
        rx=12.0,
        ry_top=4.6,
        ry_bot=4.3,
        powder_ramp=RAMPS["red"],
        cut_dx=1.8,
        cut_dy=-2.3,
        seam_x=9,
    )
    apply_nesting_shadow(img, mid_sil, RAMPS["teal"], cx_upper=13.0)

    # 3. Top beechwood sieve offset back-right (Dark wire mesh + saffron yellow powder crescent)
    top_sil = draw_sieve(
        img,
        cx=17.5,
        cy_top=5.6,
        cy_bot=10.2,
        rx=12.5,
        ry_top=4.6,
        ry_bot=4.3,
        powder_ramp=RAMPS["yellow"],
        cut_dx=-0.3,
        cut_dy=-2.25,
        seam_x=15,
    )
    apply_nesting_shadow(img, top_sil, RAMPS["red"], cx_upper=17.5)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wax-cake-stack", (32, 16), make_wax_cake_stack()),
        ("fa-salt-evaporation-pan", (32, 16), make_salt_evaporation_pan()),
        ("fa-powder-sieve-stack", (32, 32), make_powder_sieve_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()