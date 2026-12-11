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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def frect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def draw_iron_strut(img, x0, y0, x1, y1, c_out, c_dark, c_mid, c_light):
    steps = abs(x1 - x0)
    if steps == 0:
        return
    step_dir = 1 if x1 > x0 else -1
    for i in range(steps + 1):
        x = x0 + i * step_dir
        yc = int(round(y0 + (y1 - y0) * (i / float(steps))))
        pset(img, x, yc - 2, c_out)
        pset(img, x, yc - 1, c_light)
        pset(img, x, yc, c_mid)
        pset(img, x, yc + 1, c_dark)
        pset(img, x, yc + 2, c_out)


def make_anvil_iron_board():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    cream = PAL["cream"]
    copper = PAL["orange"]
    kuro = PAL["kuro"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Contact shadows under crossed legs & rear braces
    hline(img, 12, 18, 27, pave[0])
    hline(img, 30, 36, 27, pave[0])
    frect(img, 9, 28, 18, 30, pave[0])
    frect(img, 10, 28, 17, 29, asph[0])
    frect(img, 32, 28, 41, 30, pave[0])
    frect(img, 33, 28, 40, 29, asph[0])
    hline(img, 22, 28, 29, pave[0])

    # 2. Recessed rear X-legs for 3/4 depth
    draw_iron_strut(img, 32, 15, 15, 25, kuro[0], kuro[0], kuro[1], kuro[2])
    draw_iron_strut(img, 17, 15, 34, 25, kuro[0], kuro[0], kuro[1], kuro[2])
    # Rear feet & connecting side stretchers
    frect(img, 13, 25, 17, 26, kuro[1])
    hline(img, 13, 17, 24, kuro[0])
    frect(img, 32, 25, 36, 26, kuro[1])
    hline(img, 32, 36, 24, kuro[0])
    frect(img, 13, 26, 15, 27, kuro[2])
    frect(img, 34, 26, 36, 27, kuro[2])

    # 3. Foreground crossed black iron legs
    draw_iron_strut(img, 34, 16, 13, 27, kuro[0], kuro[1], kuro[2], kuro[4])
    draw_iron_strut(img, 15, 16, 36, 27, kuro[0], kuro[1], kuro[3], kuro[5])

    # Central copper pivot bolt at X intersection (25, 21..22)
    frect(img, 24, 20, 26, 22, kuro[0])
    pset(img, 25, 21, copper[5])
    pset(img, 24, 21, copper[4])
    pset(img, 25, 22, copper[2])

    # Forged flared foreground iron feet
    # Left foot (x = 10..16, y = 27..29)
    hline(img, 11, 15, 26, kuro[0])
    pset(img, 10, 27, kuro[0])
    pset(img, 11, 27, kuro[5])
    pset(img, 12, 27, kuro[4])
    pset(img, 13, 27, kuro[4])
    pset(img, 14, 27, kuro[3])
    pset(img, 15, 27, kuro[2])
    pset(img, 16, 27, kuro[0])
    pset(img, 9, 28, kuro[0])
    hline(img, 10, 12, 28, kuro[3])
    hline(img, 13, 15, 28, kuro[2])
    pset(img, 16, 28, kuro[1])
    pset(img, 17, 28, kuro[0])
    hline(img, 9, 17, 29, kuro[0])

    # Right foot (x = 33..40, y = 27..29)
    hline(img, 34, 38, 26, kuro[0])
    pset(img, 33, 27, kuro[0])
    pset(img, 34, 27, kuro[4])
    pset(img, 35, 27, kuro[4])
    pset(img, 36, 27, kuro[3])
    pset(img, 37, 27, kuro[2])
    pset(img, 38, 27, kuro[2])
    pset(img, 39, 27, kuro[0])
    pset(img, 32, 28, kuro[0])
    hline(img, 33, 35, 28, kuro[3])
    hline(img, 36, 38, 28, kuro[2])
    pset(img, 39, 28, kuro[1])
    pset(img, 40, 28, kuro[0])
    hline(img, 32, 40, 29, kuro[0])

    # 4. Iron bedplate / anvil under-frame (x = 12..37, y = 14..16)
    hline(img, 12, 37, 15, kuro[2])
    hline(img, 13, 24, 15, kuro[3])
    pset(img, 12, 15, kuro[0])
    pset(img, 37, 15, kuro[0])
    for bx in (15, 20, 25, 30, 34):
        pset(img, bx, 15, kuro[5])
    hline(img, 12, 37, 16, kuro[0])
    # Bracket lugs where legs meet bedplate
    frect(img, 14, 16, 17, 17, kuro[2])
    hline(img, 14, 17, 17, kuro[0])
    frect(img, 32, 16, 35, 17, kuro[1])
    hline(img, 32, 35, 17, kuro[0])

    # 5. Blunt steel anvil horn on the left (x = 2..13)
    horn_cols = {
        2: (6, 9, 12),
        3: (5, 9, 12),
        4: (5, 9, 12),
        5: (5, 10, 13),
        6: (5, 10, 13),
        7: (4, 10, 13),
        8: (4, 10, 14),
        9: (4, 10, 14),
        10: (4, 11, 14),
        11: (3, 11, 15),
        12: (3, 11, 15),
        13: (3, 11, 15),
    }
    for x, (yt, ym, yb) in horn_cols.items():
        if x == 2:
            vline(img, 2, yt, yb, steel[0])
            continue
        pset(img, x, yt, steel[0])
        # Top plane of horn
        for y in range(yt + 1, ym):
            if y == yt + 1:
                pset(img, x, y, steel[6] if x <= 10 else steel[5])
            else:
                pset(img, x, y, steel[4])
        # Front ridge of horn top plane
        pset(img, x, ym, steel[5] if x <= 9 else steel[4])
        # Curved front face of horn
        for y in range(ym + 1, yb):
            if y == ym + 1:
                pset(img, x, y, steel[3] if x <= 9 else steel[2])
            elif y == yb - 1:
                pset(img, x, y, steel[1])
            else:
                pset(img, x, y, steel[2])
        pset(img, x, yb, steel[0])

    # Blunt nose bevel highlight & forged hammer marks on steel horn
    vline(img, 3, 6, 8, steel[5])
    vline(img, 3, 10, 11, steel[2])
    pset(img, 7, 7, steel[5])
    pset(img, 8, 7, steel[3])
    pset(img, 10, 6, steel[5])
    pset(img, 11, 8, steel[3])
    vline(img, 13, 4, 10, steel[2])
    vline(img, 13, 11, 14, steel[1])

    # 6. Cream padded ironing board in center (x = 14..35, y = 3..14)
    hline(img, 14, 35, 3, cream[0])
    vline(img, 14, 4, 10, cream[1])
    vline(img, 14, 11, 14, cream[0])
    vline(img, 35, 4, 10, cream[1])
    vline(img, 35, 11, 14, cream[0])

    # Top padded plane (y = 4..11)
    for y in range(4, 11):
        for x in range(15, 35):
            if y == 4:
                c = cream[6] if x <= 27 else cream[5]
            elif x <= 23:
                c = cream[5]
            elif x <= 32:
                c = cream[4]
            else:
                c = cream[3]
            pset(img, x, y, c)

    # Quilted tuft dimples and tailored perimeter stitching
    for tx, ty in ((18, 6), (23, 8), (28, 6), (32, 8)):
        pset(img, tx, ty, cream[2])
        pset(img, tx - 1, ty, cream[6])
    for sx in range(16, 34, 2):
        pset(img, sx, 10, cream[3])

    # Front rounded roll and padded skirt (y = 11..14)
    for x in range(15, 35):
        pset(img, x, 11, cream[5] if x <= 25 else cream[4])
        pset(img, x, 12, cream[3] if x <= 26 else cream[2])
        pset(img, x, 13, cream[2] if x <= 23 else cream[1])
        pset(img, x, 14, cream[0])
    for rx in (17, 21, 25, 29, 33):
        pset(img, rx, 13, copper[4])

    # 7. Broad copper heel on the right (x = 36..45, y = 2..16)
    hline(img, 36, 44, 2, copper[0])
    hline(img, 36, 44, 16, copper[0])
    vline(img, 36, 2, 16, copper[0])
    vline(img, 45, 3, 15, copper[0])
    pset(img, 44, 3, copper[3])
    pset(img, 44, 15, copper[1])

    # Copper heel top plane (x = 37..44, y = 3..11)
    for y in range(3, 11):
        for x in range(37, 45):
            if y == 3 or x == 37:
                c = copper[4]
            elif x >= 43 and y >= 8:
                c = copper[2]
            else:
                c = copper[3]
            pset(img, x, y, c)
    pset(img, 37, 3, copper[5])
    pset(img, 38, 3, copper[5])
    pset(img, 37, 4, copper[5])

    # Square hardy hole (x = 40..42, y = 5..7) & copper iron-rest ribs
    frect(img, 40, 5, 42, 7, copper[1])
    hline(img, 40, 42, 5, copper[0])
    vline(img, 40, 5, 7, copper[0])
    pset(img, 42, 7, copper[4])
    hline(img, 40, 42, 8, copper[4])
    pset(img, 40, 8, copper[5])

    # Raised rest bars flanking the hardy hole
    vline(img, 38, 5, 9, copper[4])
    pset(img, 38, 5, copper[5])
    vline(img, 43, 5, 9, copper[4])
    vline(img, 44, 5, 9, copper[2])

    # Front top bevel & thick copper front block (y = 11..15)
    for x in range(37, 45):
        pset(img, x, 11, copper[5] if x <= 39 else (copper[4] if x <= 42 else copper[3]))
        pset(img, x, 12, copper[3] if x <= 41 else copper[2])
        pset(img, x, 13, copper[3] if x <= 39 else copper[2])
        pset(img, x, 14, copper[2] if x <= 40 else copper[1])
        pset(img, x, 15, copper[1])
    # Gleaming copper corner rivets on heel face
    pset(img, 38, 13, copper[5])
    pset(img, 38, 14, copper[1])
    pset(img, 43, 13, copper[4])
    pset(img, 43, 14, copper[0])

    return img


def make_cog_waffle_stove():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Contact shadow under squat stove
    hline(img, 4, 26, 30, pave[0])
    hline(img, 2, 28, 29, pave[0])
    hline(img, 4, 26, 29, asph[0])
    hline(img, 3, 27, 28, asph[0])

    # 2. Squat red stove (x = 2..28, y = 15..29)
    # Stove top plane (y = 15..21)
    hline(img, 6, 24, 15, red[0])
    hline(img, 4, 26, 16, red[4])
    pset(img, 4, 16, red[0])
    pset(img, 5, 16, red[0])
    pset(img, 25, 16, red[0])
    pset(img, 26, 16, red[0])
    hline(img, 6, 13, 16, red[5])

    for y in (17, 18, 19):
        x0, x1 = (3, 27) if y == 17 else (2, 28)
        pset(img, x0, y, red[0])
        pset(img, x1, y, red[0])
        for x in range(x0 + 1, x1):
            if x <= 9:
                pset(img, x, y, red[4])
            elif x <= 21:
                pset(img, x, y, red[3])
            else:
                pset(img, x, y, red[2])

    # Brass corner bolts on stove deck
    pset(img, 4, 18, yellow[5])
    pset(img, 4, 19, yellow[2])
    pset(img, 26, 18, yellow[4])
    pset(img, 26, 19, yellow[1])

    # Stove top front lip & overhang shadow (y = 20..21)
    pset(img, 2, 20, red[0])
    pset(img, 3, 20, red[0])
    hline(img, 4, 11, 20, red[5])
    hline(img, 12, 19, 20, red[4])
    hline(img, 20, 24, 20, red[3])
    hline(img, 25, 26, 20, red[2])
    pset(img, 27, 20, red[0])
    pset(img, 28, 20, red[0])

    pset(img, 3, 21, red[0])
    hline(img, 4, 26, 21, red[1])
    pset(img, 27, 21, red[0])

    # Squat stove front body (y = 22..26)
    for y in range(22, 27):
        pset(img, 3, y, red[0])
        pset(img, 27, y, red[0])
        for x in range(4, 9):
            if x <= 5 and y <= 25:
                pset(img, x, y, red[4])
            elif y == 26:
                pset(img, x, y, red[2])
            else:
                pset(img, x, y, red[3])
        for x in range(22, 27):
            pset(img, x, y, red[2] if x <= 24 else red[1])

    # Center skirt & two flared squat stove feet (y = 27..29)
    hline(img, 9, 21, 27, red[0])
    # Left foot
    pset(img, 3, 27, red[0])
    hline(img, 4, 5, 27, red[3])
    hline(img, 6, 7, 27, red[2])
    pset(img, 8, 27, red[0])
    pset(img, 2, 28, red[0])
    pset(img, 3, 28, red[4])
    hline(img, 4, 5, 28, red[3])
    hline(img, 6, 7, 28, red[2])
    pset(img, 8, 28, red[0])
    hline(img, 2, 8, 29, red[0])
    # Right foot
    pset(img, 22, 27, red[0])
    hline(img, 23, 24, 27, red[2])
    hline(img, 25, 26, 27, red[1])
    pset(img, 27, 27, red[0])
    pset(img, 22, 28, red[0])
    hline(img, 23, 24, 28, red[2])
    hline(img, 25, 27, 28, red[1])
    pset(img, 28, 28, red[0])
    hline(img, 22, 28, 29, red[0])

    # Firebox grate with glowing coals (x = 9..21, y = 22..26)
    hline(img, 10, 15, 22, kuro[3])
    hline(img, 16, 20, 22, kuro[2])
    pset(img, 9, 22, kuro[0])
    pset(img, 21, 22, kuro[0])
    vline(img, 9, 23, 26, kuro[0])
    vline(img, 21, 23, 26, kuro[0])
    hline(img, 10, 20, 26, kuro[1])

    for x in range(10, 20):
        if x in (12, 15, 18):
            pset(img, x, 23, kuro[1])
            pset(img, x, 24, kuro[2])
            pset(img, x, 25, kuro[0])
        else:
            pset(img, x, 23, orange[3])
            pset(img, x, 24, orange[4] if x % 2 == 0 else yellow[4])
            pset(img, x, 25, yellow[5] if x in (13, 14, 16) else orange[4])
    # Brass grate latch
    pset(img, 20, 23, kuro[1])
    pset(img, 20, 24, yellow[4])
    pset(img, 20, 25, yellow[2])

    # 3. Open lower round iron waffle press & golden waffle (x = 5..25, y = 13..20)
    hline(img, 10, 20, 13, kuro[0])
    for y, (lx, rx) in ((14, (8, 22)), (15, (6, 24)), (16, (6, 24)), (17, (6, 24)), (18, (7, 23))):
        pset(img, lx, y, kuro[0])
        pset(img, rx, y, kuro[0])
        pset(img, lx + 1, y, kuro[4])
        pset(img, rx - 1, y, kuro[2])
    # Side cog lugs on lower pan
    for ly in (16, 17):
        pset(img, 5, ly, kuro[0])
        pset(img, 6, ly, kuro[4])
        pset(img, 25, ly, kuro[0])
        pset(img, 24, ly, kuro[2])
    pset(img, 6, 15, kuro[0])
    pset(img, 6, 18, kuro[0])
    pset(img, 24, 15, kuro[0])
    pset(img, 24, 18, kuro[0])

    # Lower pan front wall & stubby front handle tab (y = 19..20)
    pset(img, 8, 19, kuro[0])
    hline(img, 9, 13, 19, kuro[3])
    hline(img, 14, 16, 19, kuro[5])
    hline(img, 17, 19, 19, kuro[2])
    hline(img, 20, 21, 19, kuro[1])
    pset(img, 22, 19, kuro[0])
    hline(img, 9, 21, 20, kuro[0])
    hline(img, 14, 16, 20, kuro[2])
    hline(img, 14, 16, 21, kuro[0])
    pset(img, 13, 20, kuro[0])
    pset(img, 17, 20, kuro[0])

    # Golden waffle inside open lower pan (x = 8..22, y = 14..18)
    # Back ridge y = 14
    pset(img, 9, 14, yellow[2])
    hline(img, 10, 15, 14, yellow[5])
    hline(img, 16, 20, 14, yellow[4])
    pset(img, 21, 14, yellow[2])

    # Middle ridge y = 16
    pset(img, 8, 16, yellow[4])
    hline(img, 9, 14, 16, yellow[5])
    hline(img, 15, 19, 16, yellow[4])
    hline(img, 20, 21, 16, yellow[3])
    pset(img, 22, 16, yellow[2])

    # Pocket rows y = 15 and y = 17 (4 golden pockets matching upper lid!)
    for py in (15, 17):
        pset(img, 8, py, yellow[4] if py == 15 else yellow[3])
        pset(img, 22, py, yellow[2] if py == 15 else yellow[1])
        for rx, rc in ((9, yellow[5]), (12, yellow[5]), (15, yellow[4]), (18, yellow[4]), (21, yellow[3])):
            pset(img, rx, py, rc if py == 15 else yellow[3])
        for px0 in (10, 13, 16, 19):
            pset(img, px0, py, yellow[1])
            pset(img, px0 + 1, py, orange[2])

    # Front golden waffle crust edge y = 18
    pset(img, 9, 18, yellow[2])
    hline(img, 10, 13, 18, yellow[4])
    hline(img, 14, 18, 18, yellow[3])
    hline(img, 19, 20, 18, yellow[2])
    pset(img, 21, 18, yellow[1])

    # 4. Upright toothed iron lid with deep square pockets (x = 4..26, y = 1..13)
    lid_mask = set()
    disk_spans = {
        3: (9, 21),
        4: (8, 22),
        5: (7, 23),
        6: (7, 23),
        7: (7, 23),
        8: (7, 23),
        9: (7, 23),
        10: (7, 23),
        11: (8, 22),
        12: (9, 21),
        13: (11, 19),
    }
    for y, (x0, x1) in disk_spans.items():
        for x in range(x0, x1 + 1):
            lid_mask.add((x, y))

    # Add 7 chunky radial cog teeth around the upright lid
    # Top center tooth
    for y in (1, 2):
        for x in range(13, 18):
            lid_mask.add((x, y))
    # Upper-left & upper-right diagonal teeth
    for x in range(8, 12):
        lid_mask.add((x, 2))
        lid_mask.add((x, 3))
    lid_mask.add((7, 3))
    lid_mask.add((7, 4))
    for x in range(19, 23):
        lid_mask.add((x, 2))
        lid_mask.add((x, 3))
    lid_mask.add((23, 3))
    lid_mask.add((23, 4))
    # Mid-left & mid-right teeth
    for y in range(5, 8):
        for x in range(4, 7):
            lid_mask.add((x, y))
        for x in range(24, 27):
            lid_mask.add((x, y))
    # Lower-left & lower-right teeth
    for y in range(9, 12):
        for x in range(4, 7):
            lid_mask.add((x, y))
        for x in range(24, 27):
            lid_mask.add((x, y))

    # Render lid base metal & outline from mask
    for (x, y) in lid_mask:
        is_edge = any((x + dx, y + dy) not in lid_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            pset(img, x, y, kuro[0])
        else:
            if y <= 3 or (x <= 9 and y <= 7):
                pset(img, x, y, steel[5] if x <= 16 else kuro[5])
            elif x <= 14:
                pset(img, x, y, kuro[4])
            elif x <= 19:
                pset(img, x, y, kuro[3])
            else:
                pset(img, x, y, kuro[2])

    # Crisp internal waffle iron grid & 8 deep 2x2 square pockets (x = 9..21, y = 4..10)
    hline(img, 9, 15, 4, kuro[5])
    hline(img, 16, 21, 4, kuro[4])
    hline(img, 9, 15, 7, kuro[5])
    hline(img, 16, 21, 7, kuro[4])
    hline(img, 9, 15, 10, kuro[4])
    hline(img, 16, 21, 10, kuro[3])

    for vx, vc in ((9, kuro[5]), (12, kuro[5]), (15, kuro[4]), (18, kuro[4]), (21, kuro[3])):
        vline(img, vx, 4, 10, vc)
    pset(img, 12, 7, steel[5])
    pset(img, 15, 7, kuro[6])

    # Stamp 4x2 deep 2x2 square pockets
    for py0 in (5, 8):
        for px0 in (10, 13, 16, 19):
            pset(img, px0, py0, kuro[0])
            pset(img, px0 + 1, py0, kuro[0])
            pset(img, px0, py0 + 1, kuro[0])
            pset(img, px0 + 1, py0 + 1, kuro[1])

    # Lower bezel & twin hinge knuckles at y = 11..13
    hline(img, 9, 15, 11, kuro[3])
    hline(img, 16, 21, 11, kuro[2])
    hline(img, 10, 20, 12, kuro[2])
    for hx in (11, 12, 18, 19):
        pset(img, hx, 12, kuro[4])
        pset(img, hx, 13, kuro[1])
    hline(img, 10, 20, 13, kuro[0])

    return img


def draw_braided_oak_leg(img, x_left, y_top, y_end, shade_shift=0):
    cedar = PAL["cedar"]

    def sh(idx):
        return cedar[max(1, min(6, idx - shade_shift))]

    for y in range(y_top, y_end + 1):
        phase = (y - y_top) % 4
        if phase == 0:
            row = [(0, cedar[0]), (1, sh(5)), (2, sh(6)), (3, sh(4)), (4, cedar[1]), (5, sh(3)), (6, cedar[0])]
        elif phase == 1:
            # Scalloped 1px indent on left
            row = [(1, cedar[0]), (2, sh(3)), (3, sh(5)), (4, sh(4)), (5, sh(2)), (6, cedar[0])]
        elif phase == 2:
            row = [(0, cedar[0]), (1, sh(4)), (2, cedar[1]), (3, sh(5)), (4, sh(4)), (5, sh(2)), (6, cedar[0])]
        else:
            # Scalloped 1px indent on right
            row = [(0, cedar[0]), (1, sh(5)), (2, sh(4)), (3, sh(3)), (4, sh(2)), (5, cedar[0])]
        for dx, col in row:
            pset(img, x_left + dx, y, col)


def draw_flared_brass_ferrule(img, x_left, y_clasp, shade_shift=0):
    yel = PAL["yellow"]

    def br(idx):
        return yel[max(1, min(5, idx - shade_shift))]

    # Brass beard-clasp ring cinching bottom of braid (width 7)
    clasp = [yel[0], br(4), br(5), br(4), br(3), br(2), yel[0]]
    for dx, c in enumerate(clasp):
        pset(img, x_left + dx, y_clasp, c)

    # Upper square ferrule collar with center-front corner ridge at dx = 3 (width 7)
    collar = [yel[0], br(4), br(3), br(5), br(2), br(1), yel[0]]
    for dx, c in enumerate(collar):
        pset(img, x_left + dx, y_clasp + 1, c)

    # Flared square step against floor (widens to 9px: dx = -1..7)
    flare_top = [yel[0], br(5), br(5), br(4), br(5), br(3), br(2), br(1), yel[0]]
    for i, c in enumerate(flare_top):
        pset(img, x_left - 1 + i, y_clasp + 2, c)

    # Lower square flared vertical face (width 9)
    flare_wall = [yel[0], br(4), br(3), br(3), br(4), br(2), br(1), br(1), yel[0]]
    for i, c in enumerate(flare_wall):
        pset(img, x_left - 1 + i, y_clasp + 3, c)

    # Crisp square base outline against floor
    hline(img, x_left - 1, x_left + 7, y_clasp + 4, yel[0])


def make_beard_braid_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    leather = PAL["brick"]
    cedar = PAL["cedar"]
    brass = PAL["yellow"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Contact shadows under the three flared square brass ferrules
    # Left foot shadow
    frect(img, 0, 25, 10, 26, pave[0])
    hline(img, 1, 9, 25, asph[0])
    # Right foot shadow
    frect(img, 20, 25, 30, 26, pave[0])
    hline(img, 21, 29, 25, asph[0])
    # Front-center foot shadow
    frect(img, 10, 29, 20, 30, pave[0])
    hline(img, 11, 19, 29, asph[0])

    # 2. Recessed oak under-seat apron frame tying the 3 legs together
    frect(img, 8, 11, 22, 13, cedar[1])
    hline(img, 8, 22, 14, cedar[0])
    hline(img, 9, 14, 12, cedar[2])

    # 3. Left and right thick braided oak legs + square flared brass ferrules
    draw_braided_oak_leg(img, 2, 8, 20, shade_shift=0)
    draw_flared_brass_ferrule(img, 2, 21, shade_shift=0)

    draw_braided_oak_leg(img, 22, 8, 20, shade_shift=1)
    draw_flared_brass_ferrule(img, 22, 21, shade_shift=1)

    # 4. Front-center thick braided oak leg + square flared brass ferrule
    draw_braided_oak_leg(img, 12, 13, 24, shade_shift=0)
    draw_flared_brass_ferrule(img, 12, 25, shade_shift=0)

    # 5. Triangular leather seat (top plane y = 2..11 + front beveled skirt y = 6..15)
    top_spans = {
        2: (9, 21),
        3: (5, 25),
        4: (3, 27),
        5: (3, 27),
        6: (4, 26),
        7: (6, 24),
        8: (8, 22),
        9: (10, 20),
        10: (12, 18),
        11: (13, 17),
    }

    # Find lowest top-plane y for each x column to extrude the 3D front leather skirt
    front_edge_y = {}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x not in front_edge_y or y > front_edge_y[x]:
                front_edge_y[x] = y

    # Paint top plane of triangular leather seat
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2 or (y == 3 and (x <= 8 or x >= 22)) or (y in (4, 5) and (x == 3 or x == 27)):
                pset(img, x, y, leather[0])
            elif y == 3 or (y == 4 and x <= 17):
                pset(img, x, y, leather[5])
            elif x <= 15:
                pset(img, x, y, leather[4])
            elif x <= 22:
                pset(img, x, y, leather[3])
            else:
                pset(img, x, y, leather[2])

    # Dished saddle contour & light tan saddle-stitching on leather top
    hline(img, 10, 16, 5, leather[3])
    hline(img, 11, 15, 6, leather[2])
    hline(img, 16, 19, 6, leather[3])
    hline(img, 13, 17, 7, leather[4])
    pset(img, 15, 8, leather[5])

    stitch_pts = [
        (7, 4), (10, 4), (13, 4), (16, 4), (19, 4), (22, 4),
        (6, 6), (8, 7), (10, 8), (12, 9), (14, 10),
        (24, 6), (22, 7), (20, 8), (18, 9), (16, 10),
    ]
    for sx, sy in stitch_pts:
        pset(img, sx, sy, leather[6] if sx <= 15 else leather[5])

    # Extrude front left & front right leather cushion thickness + brass upholstery tacks
    for x, yt in front_edge_y.items():
        if x == 3 or x == 27:
            pset(img, x, yt, leather[0])
            pset(img, x, yt + 1, leather[0])
            pset(img, x, yt + 2, leather[0])
            continue

        # Front lip bevel highlight separating top plane from front face
        if x < 15:
            pset(img, x, yt, leather[5])
        elif x == 15:
            pset(img, x, yt, leather[4])
        else:
            pset(img, x, yt, leather[3])

        # 3px vertical leather skirt + bottom outline
        if x < 15:
            pset(img, x, yt + 1, leather[4])
            pset(img, x, yt + 2, leather[3])
            pset(img, x, yt + 3, leather[2])
        elif x == 15:
            pset(img, x, yt + 1, leather[3])
            pset(img, x, yt + 2, leather[2])
            pset(img, x, yt + 3, leather[1])
        else:
            pset(img, x, yt + 1, leather[2])
            pset(img, x, yt + 2, leather[1])
            pset(img, x, yt + 3, leather[1])
        pset(img, x, yt + 4, leather[0])

    # Brass upholstery studs along front leather faces
    for tx in (6, 9, 12):
        pset(img, tx, front_edge_y[tx] + 2, brass[5])
    pset(img, 15, front_edge_y[15] + 2, brass[4])
    for tx in (18, 21, 24):
        pset(img, tx, front_edge_y[tx] + 2, brass[3])

    return img


def verify_sprite(name, img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != expected {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-anvil-iron-board", (48, 32), make_anvil_iron_board()),
        ("fa-dwarven-cog-waffle-stove", (32, 32), make_cog_waffle_stove()),
        ("fa-dwarven-beard-braid-stool", (32, 32), make_beard_braid_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()