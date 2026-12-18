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


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, color)


def hline(img, x0, x1, y, color):
    rect(img, x0, y, x1, y, color)


def vline(img, x, y0, y1, color):
    rect(img, x, y0, x, y1, color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_shale_bookends():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    K = PAL["kuro"]
    R = PAL["red"]
    C = PAL["cream"]
    Y = PAL["yellow"]
    S = PAL["asphalt"]

    # Opaque floor contact shadow
    hline(img, 2, 29, 29, S[0])
    put(img, 2, 29, S[1])
    put(img, 30, 29, S[1])
    put(img, 30, 28, S[0])
    hline(img, 8, 23, 30, S[0])
    put(img, 8, 30, S[1])
    put(img, 23, 30, S[1])

    # --- Left broad red ledger (x=9..13, y=7..28) ---
    rect(img, 9, 7, 13, 28, R[0])
    # 3/4 top plane: red leather boards + recessed cream pages
    put(img, 10, 8, R[4])
    put(img, 11, 8, R[3])
    put(img, 12, 8, R[2])
    vline(img, 10, 9, 12, R[4])
    for y, (c1, c2) in zip(
        range(9, 13), [(C[5], C[3]), (C[3], C[2]), (C[5], C[4]), (C[4], C[2])]
    ):
        put(img, 11, y, c1)
        put(img, 12, y, c2)
    # Front spine collar
    put(img, 10, 13, R[4])
    put(img, 11, 13, R[5])
    put(img, 12, 13, R[3])
    # Front spine face
    for y in range(14, 28):
        put(img, 10, y, R[3])
        put(img, 11, y, R[4] if y < 22 else R[3])
        put(img, 12, y, R[2] if y < 20 else R[1])
    put(img, 11, 14, R[5])
    # Gold spine ribs
    for by in (16, 21, 25):
        put(img, 10, by, Y[3])
        put(img, 11, by, Y[5])
        put(img, 12, by, Y[2])
        put(img, 10, by + 1, R[1])
        put(img, 11, by + 1, R[2])
        put(img, 12, by + 1, R[1])

    # --- Right broad red ledger (x=18..22, y=8..28) ---
    rect(img, 18, 8, 22, 28, R[0])
    # 3/4 top plane
    put(img, 19, 9, R[3])
    put(img, 20, 9, R[3])
    put(img, 21, 9, R[2])
    vline(img, 21, 10, 13, R[2])
    for y, (c1, c2) in zip(
        range(10, 14), [(C[5], C[3]), (C[3], C[2]), (C[4], C[3]), (C[3], C[2])]
    ):
        put(img, 19, y, c1)
        put(img, 20, y, c2)
    # Front spine collar
    put(img, 19, 14, R[4])
    put(img, 20, 14, R[4])
    put(img, 21, 14, R[2])
    # Front spine face
    for y in range(15, 28):
        put(img, 19, y, R[3] if y < 22 else R[2])
        put(img, 20, y, R[3])
        put(img, 21, y, R[1])
    put(img, 19, 15, R[4])
    for by in (17, 22, 25):
        put(img, 19, by, Y[3])
        put(img, 20, by, Y[4])
        put(img, 21, by, Y[1])
        put(img, 19, by + 1, R[1])
        put(img, 20, by + 1, R[1])
        put(img, 21, by + 1, R[0])

    # --- Tallest middle broad red ledger (x=13..18, y=3..28) ---
    rect(img, 13, 3, 18, 28, R[0])
    # 3/4 top plane (y=4..10)
    put(img, 14, 4, R[4])
    put(img, 15, 4, R[4])
    put(img, 16, 4, R[3])
    put(img, 17, 4, R[2])
    vline(img, 14, 5, 9, R[4])
    vline(img, 17, 5, 9, R[2])
    page_rows = [
        (C[3], C[2]),
        (C[6], C[5]),
        (C[4], C[2]),
        (C[5], C[4]),
        (C[4], C[3]),
    ]
    for y, (c1, c2) in zip(range(5, 10), page_rows):
        put(img, 15, y, c1)
        put(img, 16, y, c2)
    # Rounded spine top lip (y=10)
    put(img, 14, 10, R[4])
    put(img, 15, 10, R[5])
    put(img, 16, 10, R[4])
    put(img, 17, 10, R[3])
    # Tall front spine face (y=11..27)
    for y in range(11, 28):
        put(img, 14, y, R[3])
        put(img, 15, y, R[4])
        put(img, 16, y, R[3] if y < 23 else R[2])
        put(img, 17, y, R[1])
    put(img, 15, 11, R[5])
    put(img, 15, 12, R[5])
    # Raised gold clasps/bands and embossed dwarven seal
    for by in (13, 19, 24):
        put(img, 14, by, Y[3])
        put(img, 15, by, Y[5])
        put(img, 16, by, Y[4])
        put(img, 17, by, Y[1])
        put(img, 14, by + 1, R[1])
        put(img, 15, by + 1, R[2])
        put(img, 16, by + 1, R[1])
        put(img, 17, by + 1, R[0])
    put(img, 15, 16, Y[5])
    put(img, 16, 16, Y[3])
    put(img, 15, 17, Y[3])
    put(img, 16, 17, Y[1])

    # --- Left heavy triangular slate peak (x=1..8) ---
    left_cols = {
        1: (20, 25),
        2: (18, 24),
        3: (15, 22),
        4: (13, 20),
        5: (10, 18),
        6: (8, 16),
        7: (6, 14),
        8: (6, 14),
    }
    for x, (yb, yr) in left_cols.items():
        if x == 1:
            vline(img, x, yb, 28, K[0])
            continue
        put(img, x, yb, K[0])
        if x < 7 and yb - 1 >= left_cols[x + 1][0]:
            for oy in range(left_cols[x + 1][0], yb):
                put(img, x, oy, K[0])
        # 3/4 sloped top shale plane facing top-left light
        for y in range(yb + 1, yr):
            shade = K[6] if (x + y) % 4 != 0 else K[4]
            if y == yb + 1:
                shade = K[5]
            put(img, x, y, shade)
        # Bright ridge lip separating top plane from front cliff
        put(img, x, yr, K[7] if x in (5, 6, 7) else K[6])
        # Front vertical shale triangular cliff face
        for y in range(yr + 1, 28):
            if y == 25:
                shade = K[4]  # carved base step bevel
            elif y in (18, 22):
                shade = K[1]  # laminar shale fissure
            elif y in (19, 23):
                shade = K[4] if x < 6 else K[3]
            else:
                shade = K[3] if x <= 5 else K[2]
            if x == 8 and y >= 15:
                shade = K[1] if y in (18, 22, 26, 27) else K[2]
            put(img, x, y, shade)
        put(img, x, 28, K[0])
    # Ensure crisp outer peak outline at x=8 above left book
    put(img, 8, 6, K[0])

    # --- Right heavy triangular slate peak (x=23..30) ---
    right_cols = {
        23: (6, 14),
        24: (6, 14),
        25: (8, 16),
        26: (10, 18),
        27: (13, 20),
        28: (15, 22),
        29: (18, 24),
        30: (20, 25),
    }
    for x, (yb, yr) in right_cols.items():
        if x == 30:
            vline(img, x, yb, 28, K[0])
            continue
        put(img, x, yb, K[0])
        if x > 24 and yb - 1 >= right_cols[x - 1][0]:
            for oy in range(right_cols[x - 1][0], yb):
                put(img, x, oy, K[0])
        # 3/4 sloped top shale plane (facing top-right, slightly cooler than left peak)
        for y in range(yb + 1, yr):
            shade = K[5] if (x - y) % 4 != 0 else K[3]
            if x in (23, 24) and y <= yb + 3:
                shade = K[6]
            put(img, x, y, shade)
        # Front ridge lip
        put(img, x, yr, K[6] if x in (23, 24, 25) else K[5])
        # Front vertical shale cliff face
        for y in range(yr + 1, 28):
            if y == 25:
                shade = K[3]
            elif y in (17, 21):
                shade = K[1]
            elif y in (18, 22):
                shade = K[3] if x < 27 else K[2]
            else:
                shade = K[2] if x < 27 else K[1]
            put(img, x, y, shade)
        put(img, x, 28, K[0])
    put(img, 23, 6, K[0])
    put(img, 23, 7, K[0])

    return img


def draw_horned_helmet_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ST = PAL["steel"]
    BZ = PAL["yellow"]
    BL = PAL["blue"]
    SH = PAL["asphalt"]

    # Opaque floor contact shadow beneath upturned helmet dome
    hline(img, 9, 23, 29, SH[0])
    put(img, 8, 28, SH[1])
    put(img, 9, 29, SH[1])
    put(img, 23, 29, SH[1])
    put(img, 24, 28, SH[0])
    hline(img, 11, 21, 30, SH[0])

    # --- Upturned giant steel helmet bowl (y=12..28) ---
    bowl_spans = {
        12: (8, 23),
        13: (7, 24),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (7, 24),
        23: (8, 23),
        24: (8, 23),
        25: (9, 22),
        26: (10, 21),
        27: (10, 21),
        28: (11, 20),
    }
    for y, (x0, x1) in bowl_spans.items():
        if y == 28:
            hline(img, x0, x1, y, ST[0])
            continue
        put(img, x0, y, ST[0])
        put(img, x1, y, ST[0])
        for x in range(x0 + 1, x1):
            if y <= 16:
                # Dark interior cavity of upturned helmet
                put(img, x, y, ST[1] if x > 15 else ST[2])
            else:
                # Rounded steel exterior lit from top-left
                t = (x - x0) / max(1, (x1 - x0))
                if t < 0.22:
                    c = ST[5]
                elif t < 0.45:
                    c = ST[4]
                elif t < 0.68:
                    c = ST[3]
                elif t < 0.85:
                    c = ST[2]
                else:
                    c = ST[1]
                if y >= 26:
                    # Rolled crown foot-ring at bottom of upturned helmet
                    c = ST[4] if t < 0.35 else (ST[2] if t < 0.7 else ST[1])
                put(img, x, y, c)

    # Bottom crown stand crease & specular shine on steel dome
    hline(img, 11, 20, 26, ST[1])
    rect(img, 9, 20, 10, 22, ST[6])
    put(img, 11, 21, ST[5])
    # Central vertical dwarven helmet ridge & cheek seams
    for y in range(20, 26):
        put(img, 15, y, ST[5])
        put(img, 16, y, ST[2])
    put(img, 10, 23, ST[3])
    put(img, 11, 24, ST[3])
    put(img, 21, 23, ST[1])
    put(img, 20, 24, ST[1])

    # Back bronze rim arc of helmet opening (visible at left/right behind linen)
    for x in range(8, 24):
        put(img, x, 11, BZ[0])
    for x in (7, 8, 9):
        put(img, x, 12, BZ[4])
        put(img, x, 13, BZ[3])
    for x in (22, 23, 24):
        put(img, x, 12, BZ[3])
        put(img, x, 13, BZ[2])
    put(img, 6, 13, BZ[0])
    put(img, 25, 13, BZ[0])

    # --- Mound of folded blue linen overflowing the upturned helmet (y=4..17) ---
    # Layer 1 (lowest wide folded sheet tucked inside helmet mouth, x=7..24, y=11..17)
    for y in range(12, 17):
        for x in range(8, 24):
            c = BL[4] if x < 14 else (BL[3] if x < 20 else BL[2])
            if y == 15 and 9 <= x <= 21:
                c = BL[1]  # horizontal cloth fold tuck
            elif y == 16:
                c = BL[2] if x < 17 else BL[1]
            put(img, x, y, c)
    put(img, 7, 13, BL[0])
    put(img, 7, 14, BL[0])
    put(img, 24, 13, BL[0])
    put(img, 24, 14, BL[0])
    hline(img, 8, 23, 17, BL[0])

    # Layer 2 (middle neatly folded linen towel, x=8..22, y=7..13)
    hline(img, 9, 21, 7, BL[0])
    vline(img, 8, 8, 12, BL[0])
    vline(img, 22, 8, 12, BL[0])
    # 3/4 top plane of middle fold (y=8..10)
    for y in range(8, 11):
        for x in range(9, 22):
            c = BL[5] if (x < 15 and y <= 9) else (BL[4] if x < 19 else BL[3])
            put(img, x, y, c)
    # Front rolled edge & crease of middle fold (y=11..13)
    for x in range(9, 22):
        put(img, x, 11, BL[4] if x < 14 else BL[3])
        put(img, x, 12, BL[1] if 10 <= x <= 19 else BL[2])
        put(img, x, 13, BL[0] if 10 <= x <= 20 else BL[1])

    # Layer 3 (top folded blue linen crown, x=10..20, y=4..9)
    hline(img, 11, 19, 4, BL[0])
    vline(img, 10, 5, 8, BL[0])
    vline(img, 20, 5, 8, BL[0])
    # 3/4 top plane of top folded towel (y=5..6)
    for x in range(11, 20):
        put(img, x, 5, BL[5] if x < 17 else BL[4])
        put(img, x, 6, BL[5] if x < 15 else BL[4])
    # Front folded edge & inner U-fold seam (y=7..9)
    for x in range(11, 20):
        put(img, x, 7, BL[4] if x < 15 else BL[3])
        put(img, x, 8, BL[1] if 12 <= x <= 17 else (BL[3] if x < 12 else BL[2]))
        put(img, x, 9, BL[0])

    # --- Front riveted bronze brow-band of upturned helmet (y=15..19) ---
    for x in range(7, 25):
        ry = 15 if x in (7, 24) else (16 if x in (8, 9, 22, 23) else 17)
        put(img, x, ry, BZ[0])
        b_top = BZ[5] if x < 13 else (BZ[4] if x < 19 else BZ[3])
        b_bot = BZ[3] if x < 14 else (BZ[2] if x < 20 else BZ[1])
        put(img, x, ry + 1, b_top)
        put(img, x, ry + 2, b_bot)
        put(img, x, ry + 3, BZ[0])
    # Bronze rivets along brow-band
    for rx in (9, 12, 19, 22):
        ry = 17 if rx in (9, 22) else 18
        put(img, rx, ry, BZ[5] if rx < 16 else BZ[4])
    # Central upturned bronze nasal-guard / keystone plate (x=14..17, y=16..20)
    rect(img, 14, 16, 17, 20, BZ[0])
    put(img, 15, 17, BZ[5])
    put(img, 16, 17, BZ[4])
    put(img, 15, 18, BZ[4])
    put(img, 16, 18, BZ[3])
    put(img, 15, 19, BZ[3])
    put(img, 16, 19, BZ[2])

    # --- Two blunt bronze horns curving up beside the linen mound ---
    # Left bronze horn socket & upward curving shaft (x=1..7, y=6..22)
    rect(img, 5, 17, 7, 22, BZ[0])
    vline(img, 6, 18, 21, BZ[3])
    put(img, 6, 18, BZ[5])
    left_horn_rows = {
        6: (2, 4),
        7: (1, 5),
        8: (1, 5),
        9: (1, 5),
        10: (1, 5),
        11: (1, 4),
        12: (1, 4),
        13: (1, 4),
        14: (1, 4),
        15: (1, 4),
        16: (1, 5),
        17: (2, 5),
        18: (2, 6),
        19: (2, 6),
        20: (3, 6),
        21: (4, 6),
    }
    for y, (x0, x1) in left_horn_rows.items():
        if y in (6, 21):
            hline(img, x0, x1, y, BZ[0])
            continue
        put(img, x0, y, BZ[0])
        put(img, x1, y, BZ[0])
        for x in range(x0 + 1, x1):
            if y in (7, 8):
                # 3/4 flat oval top plane of blunt horn tip
                put(img, x, y, BZ[5] if x <= 3 else BZ[4])
            elif y == 9:
                # Sharp front-top bevel of blunt tip
                put(img, x, y, BZ[5])
            else:
                if x == x0 + 1:
                    put(img, x, y, BZ[5] if y < 15 else BZ[4])
                elif x == x1 - 1 and x1 - x0 >= 3:
                    put(img, x, y, BZ[2] if y > 16 else BZ[3])
                else:
                    put(img, x, y, BZ[3])
    put(img, 3, 20, BZ[0])

    # Right bronze horn socket & upward curving shaft (x=24..30, y=6..22)
    rect(img, 24, 17, 26, 22, BZ[0])
    vline(img, 25, 18, 21, BZ[2])
    put(img, 25, 18, BZ[4])
    right_horn_rows = {
        6: (27, 29),
        7: (26, 30),
        8: (26, 30),
        9: (26, 30),
        10: (26, 30),
        11: (27, 30),
        12: (27, 30),
        13: (27, 30),
        14: (27, 30),
        15: (27, 30),
        16: (26, 30),
        17: (26, 29),
        18: (25, 29),
        19: (25, 29),
        20: (25, 28),
        21: (25, 27),
    }
    for y, (x0, x1) in right_horn_rows.items():
        if y in (6, 21):
            hline(img, x0, x1, y, BZ[0])
            continue
        put(img, x0, y, BZ[0])
        put(img, x1, y, BZ[0])
        for x in range(x0 + 1, x1):
            if y in (7, 8):
                # 3/4 flat oval top plane of right blunt horn tip
                put(img, x, y, BZ[4] if x <= 28 else BZ[3])
            elif y == 9:
                put(img, x, y, BZ[5] if x == 27 else BZ[4])
            else:
                if x == x0 + 1:
                    put(img, x, y, BZ[4] if y < 16 else BZ[3])
                elif x == x1 - 1:
                    put(img, x, y, BZ[1] if y > 15 else BZ[2])
                else:
                    put(img, x, y, BZ[2])
    put(img, 28, 20, BZ[0])

    return img


def draw_granite_pig_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    G = PAL["stone"]
    CU = PAL["aka"]
    SH = PAL["asphalt"]

    # Opaque floor contact shadow beneath copper plinth
    hline(img, 4, 29, 29, SH[0])
    put(img, 3, 29, SH[1])
    vline(img, 29, 21, 28, SH[0])
    put(img, 29, 20, SH[1])

    # --- Rectangular copper plinth in strict 3/4 top-down (x=3..28, y=19..28) ---
    rect(img, 3, 19, 28, 28, CU[0])
    # Plinth 3/4 top rectangular plane (y=20..23)
    for y in range(20, 24):
        for x in range(4, 28):
            c = CU[5] if x < 13 else (CU[4] if x < 22 else CU[3])
            if y == 20 and x < 16:
                c = CU[6]
            if x == 4:
                c = CU[6]
            put(img, x, y, c)
    # Gleaming front top bevel edge of copper plinth (y=24)
    for x in range(4, 28):
        c = CU[7] if 5 <= x <= 11 else (CU[6] if x < 20 else CU[5])
        put(img, x, 24, c)
    # Front vertical molded copper plinth face (y=25..27)
    for x in range(4, 28):
        put(img, x, 25, CU[4] if x < 17 else CU[3])
        put(img, x, 26, CU[2] if 5 <= x <= 26 else CU[3])
        put(img, x, 27, CU[3] if x < 18 else (CU[2] if x < 26 else CU[1]))
    # Recessed panel rivets on copper plinth front
    for rx in (6, 12, 19, 25):
        put(img, rx, 26, CU[6] if rx < 18 else CU[5])
        put(img, rx + 1, 26, CU[1])

    # Pig shadow cast onto copper plinth top plane
    rect(img, 9, 21, 25, 22, CU[2])
    hline(img, 10, 24, 20, CU[3])

    # --- Squat granite pig statue standing on plinth (facing left) ---
    # Far legs (higher up on 3/4 plinth top, y=18..21)
    rect(img, 8, 18, 10, 21, G[0])
    vline(img, 9, 19, 20, G[2])
    rect(img, 19, 18, 21, 21, G[0])
    vline(img, 20, 19, 20, G[2])

    # Far ear peeking on top-left of head (x=8..10, y=4..6)
    rect(img, 8, 4, 10, 6, G[0])
    put(img, 9, 5, G[5])

    # Short blocky snout protruding left (x=3..7, y=10..16)
    rect(img, 3, 10, 7, 16, G[0])
    # Snout 3/4 top plane (y=11..12)
    put(img, 4, 11, G[6])
    put(img, 5, 11, G[6])
    put(img, 6, 11, G[5])
    put(img, 4, 12, G[6])
    put(img, 5, 12, G[5])
    put(img, 6, 12, G[5])
    # Blocky snout front bevel, nostril & side plane (y=13..15)
    put(img, 4, 13, G[4])
    put(img, 4, 14, G[1])  # carved nostril slot
    put(img, 4, 15, G[3])
    for y in (13, 14, 15):
        put(img, 5, y, G[4] if y == 13 else G[3])
        put(img, 6, y, G[4] if y == 13 else G[3])

    # Main squat blocky body & head silhouette (x=6..25, y=6..19)
    hline(img, 8, 24, 6, G[0])
    put(img, 7, 7, G[0])
    vline(img, 6, 8, 17, G[0])
    put(img, 7, 18, G[0])
    hline(img, 8, 24, 19, G[0])
    vline(img, 25, 7, 18, G[0])

    # Re-open seamless snout connection into head at x=6, y=11..15
    put(img, 6, 11, G[5])
    put(img, 6, 12, G[5])
    put(img, 6, 13, G[4])
    put(img, 6, 14, G[3])
    put(img, 6, 15, G[3])

    # 3/4 broad top plane of pig head & back (y=7..12, x=7..24)
    for y in range(7, 13):
        for x in range(7, 25):
            if y == 7 and x == 7:
                continue
            c = G[5] if x < 19 else G[4]
            if y == 7 and 8 <= x <= 15:
                c = G[6]
            if y == 12 and 8 <= x <= 20:
                c = G[6]  # top-front ridge highlight catching top-left light
            elif y == 12:
                c = G[5]
            put(img, x, y, c)

    # Granite mineral speckles on top plane
    for sx, sy, sc in [(9, 9, G[4]), (12, 11, G[6]), (22, 8, G[3]), (23, 10, G[5])]:
        put(img, sx, sy, sc)

    # WIDE COIN SLOT cut into the granite back top plane (x=13..21, y=8..10)
    # Shaded top & left inner slot bevels, deep dark slot center, bright lit bottom/right lips
    hline(img, 13, 21, 8, G[1])
    put(img, 13, 9, G[1])
    hline(img, 14, 21, 9, G[0])  # wide deep coin slot opening
    hline(img, 13, 19, 10, G[6])  # bright chiseled front lip of slot
    put(img, 20, 10, G[5])
    put(img, 21, 10, G[5])
    put(img, 22, 8, G[5])
    put(img, 22, 9, G[6])

    # Near blocky carved pig ear (x=10..12, y=6..10)
    put(img, 10, 6, G[0])
    put(img, 11, 6, G[0])
    put(img, 10, 7, G[6])
    put(img, 11, 7, G[5])
    put(img, 12, 7, G[1])
    put(img, 10, 8, G[1])
    put(img, 11, 8, G[4])
    put(img, 12, 8, G[1])
    put(img, 10, 9, G[2])
    put(img, 11, 9, G[4])

    # Front flank & head cheek face (y=13..18, x=7..24)
    for y in range(13, 19):
        for x in range(7, 25):
            if x == 7 and y == 18:
                continue
            if y <= 14:
                c = G[5] if x < 11 else (G[4] if x < 20 else G[3])
            elif y <= 16:
                c = G[4] if x < 12 else (G[3] if x < 20 else G[2])
            else:
                c = G[3] if x < 10 else (G[2] if x < 18 else G[1])
            put(img, x, y, c)

    # Stern chiseled dwarven eye & granite texture speckles on flank
    put(img, 7, 12, G[6])
    put(img, 8, 12, G[6])
    put(img, 7, 13, G[0])
    put(img, 8, 13, G[1])
    for sx, sy, sc in [
        (14, 14, G[5]),
        (16, 15, G[2]),
        (18, 14, G[3]),
        (15, 16, G[4]),
        (20, 16, G[1]),
    ]:
        put(img, sx, sy, sc)

    # Near squat blocky legs planted on copper plinth top plane (y=17..22)
    # Near-front leg (x=10..13, y=17..22)
    vline(img, 10, 18, 22, G[0])
    vline(img, 13, 18, 22, G[0])
    hline(img, 10, 13, 22, G[0])
    for y in range(17, 22):
        put(img, 11, y, G[4] if y < 21 else G[3])
        put(img, 12, y, G[3] if y < 21 else G[2])
    put(img, 11, 17, G[4])

    # Near-hind leg (x=21..24, y=17..22)
    vline(img, 21, 18, 22, G[0])
    vline(img, 24, 18, 22, G[0])
    hline(img, 21, 24, 22, G[0])
    for y in range(17, 22):
        put(img, 22, y, G[3] if y < 21 else G[2])
        put(img, 23, y, G[2] if y < 21 else G[1])

    # Carved blocky granite curly tail at rear (x=25..28, y=9..14)
    rect(img, 25, 9, 28, 14, G[0])
    put(img, 28, 9, (0, 0, 0, 0))
    put(img, 28, 14, (0, 0, 0, 0))
    put(img, 26, 10, G[5])
    put(img, 27, 10, G[4])
    put(img, 27, 11, G[4])
    put(img, 26, 11, G[1])
    put(img, 27, 12, G[3])
    put(img, 26, 12, G[3])
    put(img, 25, 12, G[3])
    put(img, 26, 13, G[2])
    put(img, 25, 13, G[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-shale-bookends": draw_shale_bookends(),
        "fa-dwarven-horned-helmet-basket": draw_horned_helmet_basket(),
        "fa-dwarven-granite-pig-statue": draw_granite_pig_statue(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()