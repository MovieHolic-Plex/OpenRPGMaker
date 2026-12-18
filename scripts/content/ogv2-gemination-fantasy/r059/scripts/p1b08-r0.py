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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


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


def draw_tricorn_card_table():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    cream = PAL["cream"]
    pave = PAL["pavement"]

    # 1. Opaque contact shadows under the three legs
    hline(img, 6, 12, 30, pave[0])
    hline(img, 5, 13, 29, pave[0])
    hline(img, 7, 11, 30, kuro[0])
    hline(img, 6, 12, 29, kuro[0])

    hline(img, 35, 41, 30, pave[0])
    hline(img, 34, 42, 29, pave[0])
    hline(img, 36, 40, 30, kuro[0])
    hline(img, 35, 41, 29, kuro[0])

    hline(img, 20, 27, 27, pave[0])
    hline(img, 21, 26, 26, kuro[0])
    hline(img, 21, 26, 27, kuro[0])

    # 2. Rear center leg (receded in 3/4 depth)
    rect(img, 22, 22, 25, 26, wood[0])
    vline(img, 23, 22, 25, wood[2])
    vline(img, 24, 22, 25, wood[1])

    # 3. Left and right carved wooden legs
    # Left leg (lit from top-left)
    rect(img, 7, 18, 11, 21, wood[0])
    rect(img, 8, 22, 11, 26, wood[0])
    rect(img, 7, 27, 11, 29, wood[0])
    vline(img, 8, 18, 21, wood[5])
    vline(img, 9, 18, 21, wood[4])
    vline(img, 10, 18, 21, wood[2])
    vline(img, 9, 22, 26, wood[5])
    vline(img, 10, 22, 26, wood[3])
    px(img, 9, 24, wood[6])  # turned ring glint
    px(img, 10, 24, wood[4])
    hline(img, 8, 10, 27, wood[5])
    hline(img, 8, 10, 28, wood[3])
    px(img, 10, 27, wood[3])
    px(img, 10, 28, wood[2])

    # Right leg (shaded on right side)
    rect(img, 36, 18, 40, 21, wood[0])
    rect(img, 36, 22, 39, 26, wood[0])
    rect(img, 36, 27, 40, 29, wood[0])
    vline(img, 37, 18, 21, wood[4])
    vline(img, 38, 18, 21, wood[3])
    vline(img, 39, 18, 21, wood[1])
    vline(img, 37, 22, 26, wood[4])
    vline(img, 38, 22, 26, wood[2])
    px(img, 37, 24, wood[5])
    px(img, 38, 24, wood[3])
    hline(img, 37, 39, 27, wood[4])
    hline(img, 37, 39, 28, wood[2])
    px(img, 39, 27, wood[2])
    px(img, 39, 28, wood[1])

    # Carved corner brackets under front apron
    for bx, col_hi, col_lo in [(12, wood[4], wood[3]), (13, wood[3], wood[2])]:
        px(img, bx, 21, col_hi)
        px(img, bx, 22, wood[0])
    px(img, 12, 23, wood[0])
    for bx, col_hi, col_lo in [(34, wood[2], wood[1]), (35, wood[2], wood[1])]:
        px(img, bx, 21, col_hi)
        px(img, bx, 22, wood[0])
    px(img, 35, 23, wood[0])

    # 4. Wooden apron following the tricorn front contour
    # Left wing apron (x=5..14)
    for x in range(5, 15):
        top_y = 14 if x < 10 else 15
        bot_y = 18 if x < 8 else (19 if x < 12 else 20)
        vline(img, x, top_y, bot_y, wood[4] if x < 11 else wood[3])
        px(img, x, top_y, wood[5] if x < 10 else wood[4])
        px(img, x, bot_y, wood[0])
    vline(img, 5, 14, 18, wood[0])
    px(img, 6, 15, wood[6])
    px(img, 7, 15, wood[6])

    # Right wing apron (x=33..42)
    for x in range(33, 43):
        top_y = 14 if x > 37 else 15
        bot_y = 18 if x > 39 else (19 if x > 35 else 20)
        vline(img, x, top_y, bot_y, wood[2] if x < 38 else wood[1])
        px(img, x, top_y, wood[3] if x < 38 else wood[2])
        px(img, x, bot_y, wood[0])
    vline(img, 42, 14, 18, wood[0])

    # Center front apron (x=14..33, y=16..21)
    rect(img, 14, 16, 33, 21, wood[3])
    hline(img, 14, 24, 17, wood[5])
    hline(img, 25, 33, 17, wood[4])
    hline(img, 14, 23, 20, wood[2])
    hline(img, 24, 33, 20, wood[1])
    hline(img, 14, 33, 21, wood[0])
    vline(img, 14, 17, 20, wood[2])
    vline(img, 33, 17, 20, wood[1])

    # 5. Tricorn black felt tabletop with three upturned corners
    # Half-profile for x=2..23 (mirrored across 47 - x for x=24..45)
    left_profile = {
        2: (9, 12),
        3: (8, 13),
        4: (8, 13),
        5: (9, 14),
        6: (10, 14),
        7: (10, 14),
        8: (10, 14),
        9: (9, 14),
        10: (9, 15),
        11: (8, 15),
        12: (8, 15),
        13: (7, 15),
        14: (7, 15),
        15: (6, 15),
        16: (6, 16),
        17: (5, 16),
        18: (5, 16),
        19: (4, 16),
        20: (3, 16),
        21: (2, 16),
        22: (1, 16),
        23: (1, 16),
    }
    profile = {}
    for x, bounds in left_profile.items():
        profile[x] = bounds
        profile[47 - x] = bounds

    # Base felt fill and dark felt outline
    for x in range(2, 46):
        yt, yb = profile[x]
        for y in range(yt, yb + 1):
            # Subtle top-left to bottom-right sheen across the black felt
            if x + y < 25:
                col = kuro[3]
            elif x > 32 or y > 13:
                col = kuro[1]
            else:
                col = kuro[2]
            px(img, x, y, col)
        px(img, x, yt, kuro[0])
        px(img, x, yb, kuro[0])

    vline(img, 2, 9, 12, kuro[0])
    vline(img, 45, 9, 12, kuro[0])

    # Raised rim highlights and recessed inner lip around the tricorn tabletop
    for x in range(6, 23):
        yt, yb = profile[x]
        px(img, x, yt + 1, kuro[4] if x < 18 else kuro[5])
        if yt + 2 < yb - 1:
            px(img, x, yt + 2, kuro[1])
    for x in range(25, 42):
        yt, yb = profile[x]
        px(img, x, yt + 1, kuro[3])
        if yt + 2 < yb - 1:
            px(img, x, yt + 2, kuro[1])

    # Front rolled felt lip (above the wood apron)
    for x in range(7, 41):
        _, yb = profile[x]
        px(img, x, yb - 1, kuro[4] if x < 24 else kuro[3])
        if x in range(10, 38):
            px(img, x, yb - 2, kuro[1])

    # Sculpt the THREE UPTURNED CORNERS so each visibly curls up in 3D
    # Corner 1: Top-center tricorn peak (x=21..26, y=1..5)
    px(img, 22, 2, kuro[5])
    px(img, 21, 3, kuro[5])
    px(img, 22, 3, kuro[4])
    px(img, 23, 2, kuro[4])
    vline(img, 24, 2, 4, kuro[0])  # central upturned pinch fold
    px(img, 23, 4, kuro[1])
    px(img, 25, 2, kuro[3])
    px(img, 25, 3, kuro[3])
    px(img, 26, 3, kuro[3])
    px(img, 24, 5, kuro[1])

    # Corner 2: Left upturned wing corner (x=2..7, y=8..14)
    px(img, 3, 9, kuro[5])
    px(img, 4, 9, kuro[5])
    px(img, 5, 10, kuro[4])
    px(img, 3, 10, kuro[4])
    px(img, 4, 10, kuro[3])
    px(img, 3, 11, kuro[3])
    px(img, 4, 11, kuro[3])
    px(img, 3, 12, kuro[2])
    px(img, 4, 12, kuro[2])
    # Inner fold crease separating upturned corner flap from flat felt
    px(img, 5, 11, kuro[0])
    px(img, 6, 12, kuro[0])
    px(img, 7, 12, kuro[1])
    px(img, 5, 12, kuro[3])
    px(img, 5, 13, kuro[3])

    # Corner 3: Right upturned wing corner (x=40..45, y=8..14)
    px(img, 43, 9, kuro[4])
    px(img, 44, 9, kuro[3])
    px(img, 42, 10, kuro[4])
    px(img, 43, 10, kuro[2])
    px(img, 44, 10, kuro[2])
    px(img, 43, 11, kuro[2])
    px(img, 44, 11, kuro[1])
    px(img, 43, 12, kuro[1])
    px(img, 44, 12, kuro[1])
    # Inner fold crease on right upturned flap
    px(img, 42, 11, kuro[0])
    px(img, 41, 12, kuro[0])
    px(img, 40, 12, kuro[1])
    px(img, 42, 12, kuro[2])
    px(img, 42, 13, kuro[2])

    # 6. Red playing card on top of the black felt (x=23..31, y=7..13)
    # Rounded-corner outline in dark red[0]
    hline(img, 24, 30, 7, red[0])
    hline(img, 24, 30, 13, red[0])
    vline(img, 23, 8, 12, red[0])
    vline(img, 31, 8, 12, red[0])
    # Vivid red card body (7x5 interior: x=24..30, y=8..12)
    for cy in range(8, 13):
        for cx in range(24, 31):
            if cx + cy <= 34:
                c_col = red[4]
            elif cx + cy >= 39:
                c_col = red[2]
            else:
                c_col = red[3]
            px(img, cx, cy, c_col)
    # Crisp ivory playing-card corner indices and center diamond pip
    px(img, 24, 8, cream[6])
    px(img, 30, 12, cream[5])
    px(img, 27, 9, cream[6])
    px(img, 26, 10, cream[6])
    px(img, 27, 10, cream[6])
    px(img, 28, 10, cream[5])
    px(img, 27, 11, cream[5])

    # 7. Broad brass buckle on the front apron (x=18..29, y=16..22)
    hline(img, 19, 28, 16, yellow[0])
    hline(img, 19, 28, 22, yellow[0])
    vline(img, 18, 17, 21, yellow[0])
    vline(img, 29, 17, 21, yellow[0])

    # Thick brass buckle ring (x=19..28, y=17..21)
    hline(img, 19, 21, 17, yellow[5])
    hline(img, 22, 25, 17, yellow[4])
    hline(img, 26, 28, 17, yellow[3])

    hline(img, 19, 21, 21, yellow[3])
    hline(img, 22, 25, 21, yellow[2])
    hline(img, 26, 28, 21, yellow[1])

    vline(img, 19, 18, 20, yellow[4])
    vline(img, 20, 18, 20, yellow[3])
    vline(img, 27, 18, 20, yellow[2])
    vline(img, 28, 18, 20, yellow[1])

    # Recessed dark strap window inside buckle (x=21..26, y=18..20)
    rect(img, 21, 18, 26, 20, wood[0])
    hline(img, 21, 26, 19, wood[1])

    # Brass center post and gleaming buckle prong
    vline(img, 24, 18, 20, yellow[3])
    px(img, 24, 20, yellow[2])
    px(img, 22, 19, yellow[5])
    px(img, 23, 19, yellow[4])
    px(img, 24, 19, yellow[4])

    return img


def draw_duffel_parrot_feeder():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    blue = PAL["blue"]
    navy = PAL["navy"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the round wooden foot
    hline(img, 9, 22, 30, pave[0])
    hline(img, 7, 24, 29, pave[0])
    hline(img, 6, 25, 28, pave[0])
    hline(img, 10, 21, 29, kuro[0])
    hline(img, 8, 23, 28, kuro[0])

    # 2. Round wooden foot (x=5..26, y=23..28)
    foot_rows = {
        23: (6, 25),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (7, 24),
        28: (10, 21),
    }
    for y, (xl, xr) in foot_rows.items():
        for x in range(xl, xr + 1):
            if x < 10:
                col = wood[5]
            elif x < 15:
                col = wood[4]
            elif x < 20:
                col = wood[3]
            elif x < 23:
                col = wood[2]
            else:
                col = wood[1]
            px(img, x, y, col)
        px(img, xl, y, wood[0])
        px(img, xr, y, wood[0])

    # Top rim bevel and turned lathe groove on the round wooden foot
    hline(img, 6, 11, 24, cedar[5])
    hline(img, 12, 16, 25, wood[6])
    hline(img, 17, 21, 25, wood[4])
    hline(img, 22, 25, 24, wood[3])
    # Turned decorative groove + bottom outline
    hline(img, 8, 13, 26, wood[3])
    hline(img, 14, 19, 27, wood[2])
    hline(img, 20, 23, 26, wood[1])
    for x in range(5, 27):
        max_y = max(y for y, (xl, xr) in foot_rows.items() if xl <= x <= xr)
        px(img, x, max_y, wood[0])
    px(img, 6, 23, wood[0])
    px(img, 25, 23, wood[0])

    # 3. Blue sailcloth sack body (x=4..27, y=9..24)
    sack_rows = {
        9: (5, 26),
        10: (5, 26),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (7, 24),
        24: (9, 22),
    }
    for y, (xl, xr) in sack_rows.items():
        for x in range(xl, xr + 1):
            if x <= 6:
                col = blue[3]
            elif x <= 10:
                col = blue[4]
            elif x <= 17:
                col = blue[3]
            elif x <= 22:
                col = blue[2]
            else:
                col = blue[1]
            # Subtle bounce light near right edge
            if x == xr - 1 and 14 <= y <= 20:
                col = blue[2]
            px(img, x, y, col)
        px(img, xl, y, blue[0])
        px(img, xr, y, blue[0])

    # Sack base tuck crease into the round wooden foot
    hline(img, 7, 9, 23, blue[0])
    hline(img, 22, 24, 23, blue[0])
    hline(img, 9, 22, 24, blue[0])

    # Top-left sailcloth volume highlight and natural canvas drape folds
    vline(img, 7, 15, 20, blue[5])
    vline(img, 8, 16, 19, blue[5])
    # Gathered tension folds pulling down from the dipped rim
    for dy, fx in enumerate([13, 13, 14, 14, 15]):
        px(img, fx, 17 + dy, blue[2])
        px(img, fx - 1, 17 + dy, blue[4])
    for dy, fx in enumerate([19, 19, 18, 18]):
        px(img, fx, 17 + dy, blue[1])
        px(img, fx - 1, 17 + dy, blue[2])

    # Sailmaker vertical felled seam with tiny twine stitches
    vline(img, 10, 15, 22, blue[2])
    px(img, 11, 16, cream[4])
    px(img, 11, 19, cream[4])
    px(img, 11, 21, cream[3])

    # 4. Back arc of the open rolled sailcloth rim & hollow dark interior
    back_rim = {
        2: (11, 20),
        3: (8, 23),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
    }
    for y, (xl, xr) in back_rim.items():
        for x in range(xl, xr + 1):
            px(img, x, y, blue[4] if x < 16 else blue[2])
        px(img, xl, y, blue[0])
        px(img, xr, y, blue[0])
    hline(img, 11, 20, 2, blue[0])
    px(img, 9, 3, blue[0])
    px(img, 10, 3, blue[0])
    px(img, 21, 3, blue[0])
    px(img, 22, 3, blue[0])
    # Top-left lit crest on back rolled cuff
    hline(img, 11, 16, 3, blue[5])
    hline(img, 9, 12, 4, blue[5])
    hline(img, 17, 20, 3, blue[3])

    # Deep interior sack shadow before filling with golden corn
    for y in range(5, 13):
        hline(img, 7, 24, y, navy[1] if x < 16 else blue[0])
    rect(img, 7, 5, 24, 12, blue[0])
    rect(img, 8, 5, 16, 8, navy[1])

    # 5. Mound of golden corn exposed in the open dipped mouth
    corn_top = {
        7: 8,
        8: 7,
        9: 6,
        10: 5,
        11: 5,
        12: 4,
        13: 4,
        14: 4,
        15: 4,
        16: 4,
        17: 4,
        18: 4,
        19: 5,
        20: 5,
        21: 6,
        22: 7,
        23: 8,
    }
    for x, yt in corn_top.items():
        for y in range(yt, 15):
            if x + y < 21:
                col = yellow[4]
            elif x + y < 27:
                col = yellow[3]
            elif x < 19:
                col = orange[4]
            else:
                col = yellow[2]
            px(img, x, y, col)
        # Dark corn outline along upper mound dome
        px(img, x, yt, yellow[0] if x > 16 else yellow[1])

    # Distinct plump 2x2 / 2x1 golden corn kernel clusters for unmistakable 1x texture
    kernels_bright = [
        (13, 5), (15, 5), (11, 6), (14, 7), (9, 8),
        (12, 8), (16, 7), (10, 10), (13, 10), (11, 12), (14, 12),
    ]
    for kx, ky in kernels_bright:
        px(img, kx, ky, yellow[5])
        px(img, kx + 1, ky, yellow[4])
        px(img, kx, ky + 1, yellow[4])
        px(img, kx + 1, ky + 1, yellow[1])

    kernels_mid = [
        (17, 5), (19, 6), (17, 9), (15, 9), (20, 8),
        (16, 11), (18, 11), (15, 13), (8, 10),
    ]
    for kx, ky in kernels_mid:
        px(img, kx, ky, yellow[4])
        px(img, kx + 1, ky, orange[4])
        px(img, kx, ky + 1, yellow[3])
        px(img, kx + 1, ky + 1, yellow[1])

    kernels_shaded = [
        (21, 8), (20, 10), (22, 10), (19, 12),
    ]
    for kx, ky in kernels_shaded:
        px(img, kx, ky, yellow[3])
        px(img, kx + 1, ky, orange[3])
        px(img, kx, ky + 1, yellow[0])

    # 6. Thick rolled blue sailcloth rim DIPPING at the front over the corn mound
    # y_cuff[x] defines the top of the front/side rolled tube as it sweeps down from sides to front center
    cuff_y = {
        4: 8,
        5: 7,
        6: 8,
        7: 9,
        8: 10,
        9: 11,
        10: 12,
        11: 12,
        12: 13,
        13: 13,
        14: 14,
        15: 14,
        16: 14,
        17: 14,
        18: 13,
        19: 13,
        20: 12,
        21: 12,
        22: 11,
        23: 10,
        24: 9,
        25: 8,
        26: 7,
        27: 8,
    }
    for x, yc in cuff_y.items():
        if x in (4, 27):
            vline(img, x, yc, yc + 3, blue[0])
            continue
        # Inner seam where rolled rim meets corn mound
        if 7 <= x <= 24:
            px(img, x, yc - 1, yellow[0] if 10 <= x <= 21 else blue[0])

        # 3px plush rolled canvas tube + 1px dark overhang crease underneath
        if x <= 12:
            c_top, c_mid, c_bot = blue[5], blue[4], blue[2]
        elif x <= 18:
            c_top, c_mid, c_bot = blue[4], blue[3], blue[2]
        elif x <= 23:
            c_top, c_mid, c_bot = blue[3], blue[2], blue[1]
        else:
            c_top, c_mid, c_bot = blue[2], blue[2], blue[1]

        px(img, x, yc, c_top)
        px(img, x, yc + 1, c_mid)
        px(img, x, yc + 2, c_bot)
        px(img, x, yc + 3, blue[0])  # crisp overhang crease onto sack front

    # Smooth the outer cuff vertical connection on the left and right shoulders
    vline(img, 5, 6, 8, blue[4])
    px(img, 6, 7, blue[5])
    vline(img, 26, 6, 8, blue[2])
    vline(img, 4, 9, 12, blue[0])
    vline(img, 27, 9, 12, blue[0])

    # One stray golden kernel perched right at the dipped lip
    px(img, 15, 13, yellow[5])
    px(img, 16, 13, yellow[4])

    return img


def draw_pirate_sash_cushion():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    maple = PAL["maple"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under cushion and both splayed forked tails
    hline(img, 8, 23, 14, pave[0])
    hline(img, 9, 22, 14, kuro[0])

    hline(img, 1, 7, 14, pave[0])
    hline(img, 2, 7, 14, kuro[0])

    hline(img, 24, 30, 14, pave[0])
    hline(img, 24, 29, 14, kuro[0])

    # 2. Left forked tail spread flat across the sand (x=1..8, y=7..13)
    # Upper prong (y=7..9)
    hline(img, 1, 5, 7, maple[0])
    hline(img, 6, 7, 8, maple[0])
    px(img, 1, 8, maple[0])
    hline(img, 2, 4, 8, red[4])
    hline(img, 5, 6, 8, red[3])
    px(img, 7, 8, maple[0])
    # x=1, y=9 is transparent for sharp fork tip
    hline(img, 2, 3, 9, maple[0])
    hline(img, 4, 6, 9, red[3])
    px(img, 7, 9, maple[3])

    # Deep V-notch at y=10 (x=1,2,3 remain transparent!)
    px(img, 4, 10, maple[0])
    px(img, 5, 10, red[3])
    px(img, 6, 10, maple[3])
    px(img, 7, 10, maple[2])

    # Lower prong (y=11..13)
    # x=1, y=11 is transparent
    hline(img, 2, 3, 11, maple[0])
    px(img, 4, 11, red[3])
    hline(img, 5, 6, 11, maple[3])
    px(img, 7, 11, maple[2])

    px(img, 1, 12, maple[0])
    hline(img, 2, 3, 12, red[3])
    hline(img, 4, 5, 12, maple[3])
    px(img, 6, 12, maple[2])
    px(img, 7, 12, maple[1])

    hline(img, 1, 7, 13, maple[0])

    # 3. Right forked tail spread flat across the sand (x=24..30, y=7..13)
    # Upper prong (y=7..9)
    hline(img, 26, 30, 7, maple[0])
    px(img, 24, 8, maple[0])
    hline(img, 25, 26, 8, red[3])
    hline(img, 27, 29, 8, maple[3])
    px(img, 30, 8, maple[0])

    px(img, 24, 9, maple[2])
    hline(img, 25, 27, 9, maple[3])
    hline(img, 28, 29, 9, maple[0])
    # x=30, y=9 transparent

    # Deep V-notch at y=10 (x=28,29,30 remain transparent!)
    px(img, 24, 10, maple[1])
    hline(img, 25, 26, 10, maple[2])
    px(img, 27, 10, maple[0])

    # Lower prong (y=11..13)
    px(img, 24, 11, maple[1])
    hline(img, 25, 27, 11, maple[2])
    hline(img, 28, 29, 11, maple[0])
    # x=30, y=11 transparent

    hline(img, 24, 26, 12, maple[1])
    hline(img, 27, 29, 12, maple[2])
    px(img, 30, 12, maple[0])

    hline(img, 24, 30, 13, maple[0])

    # 4. Plump square floor cushion formed by the broad crimson sash (x=8..23, y=2..13)
    # Rounded square cushion silhouette & dark crimson outline
    hline(img, 9, 22, 2, maple[0])
    hline(img, 9, 22, 13, maple[0])
    vline(img, 8, 4, 11, maple[0])
    vline(img, 23, 4, 11, maple[0])
    px(img, 9, 3, maple[0])
    px(img, 22, 3, maple[0])
    px(img, 9, 12, maple[0])
    px(img, 22, 12, maple[0])

    # Top plane of the square cushion (y=3..7, ~45% of cushion height)
    for y in range(3, 8):
        xl = 10 if y == 3 else 9
        xr = 21 if y == 3 else 22
        for x in range(xl, xr + 1):
            if x < 13 and y <= 5:
                col = red[4]
            elif x < 17:
                col = red[3]
            elif x < 20:
                col = maple[3]
            else:
                col = maple[2]
            px(img, x, y, col)

    # Front rounded bolster edge & plump front face (y=7..12)
    hline(img, 10, 14, 7, red[4])
    hline(img, 15, 18, 7, red[3])
    hline(img, 19, 21, 7, maple[3])

    hline(img, 9, 12, 8, red[4])
    hline(img, 13, 17, 8, red[3])
    hline(img, 18, 20, 8, maple[3])
    hline(img, 21, 22, 8, maple[2])

    hline(img, 9, 13, 9, red[3])
    hline(img, 14, 18, 9, maple[3])
    hline(img, 19, 22, 9, maple[2])

    # Wrapped sash horizontal pleat & plump lower cushion belly
    hline(img, 9, 12, 10, maple[3])
    hline(img, 13, 18, 10, maple[2])
    hline(img, 19, 22, 10, maple[1])

    hline(img, 9, 15, 11, maple[2])
    hline(img, 16, 22, 11, maple[1])

    hline(img, 10, 21, 12, maple[1])

    # Gathered sash tension creases radiating from the central knot across cushion & side drapes
    px(img, 10, 5, maple[2])
    px(img, 11, 5, maple[2])
    px(img, 9, 7, red[3])
    px(img, 10, 6, red[4])
    px(img, 20, 5, maple[1])
    px(img, 21, 6, maple[1])
    px(img, 15, 8, maple[2])
    px(img, 16, 8, maple[2])

    # 5. One oversized knot on top of the cushion (x=12..19, y=1..6)
    hline(img, 13, 18, 1, maple[0])
    vline(img, 12, 2, 4, maple[0])
    vline(img, 19, 2, 5, maple[0])
    px(img, 13, 5, maple[1])
    hline(img, 14, 18, 6, maple[0])
    # Cast shadow of the oversized knot onto right/front of cushion top
    px(img, 19, 6, maple[1])
    px(img, 20, 5, maple[1])
    px(img, 20, 6, maple[1])

    # Sculpted interlocking folds inside the oversized knot (x=13..18, y=2..5)
    # Upper-left bright fold lobe
    px(img, 13, 2, red[5])
    px(img, 14, 2, red[5])
    px(img, 15, 2, red[4])
    px(img, 16, 2, red[3])
    px(img, 13, 3, red[4])
    px(img, 14, 3, red[4])
    px(img, 15, 3, red[3])
    px(img, 13, 4, red[3])
    px(img, 14, 4, red[3])

    # Diagonal knot twist crease separating the two thick wrapped bands
    px(img, 17, 2, maple[1])
    px(img, 16, 3, maple[1])
    px(img, 15, 4, maple[1])
    px(img, 14, 5, maple[1])

    # Lower-right interlocking fold lobe
    px(img, 18, 2, maple[2])
    px(img, 17, 3, red[3])
    px(img, 18, 3, maple[3])
    px(img, 16, 4, red[3])
    px(img, 17, 4, maple[3])
    px(img, 18, 4, maple[2])
    px(img, 15, 5, maple[3])
    px(img, 16, 5, maple[3])
    px(img, 17, 5, maple[2])
    px(img, 18, 5, maple[1])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tricorn-card-table", (48, 32), draw_tricorn_card_table()),
        ("fa-duffel-parrot-feeder", (32, 32), draw_duffel_parrot_feeder()),
        ("fa-pirate-sash-cushion", (32, 16), draw_pirate_sash_cushion()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()