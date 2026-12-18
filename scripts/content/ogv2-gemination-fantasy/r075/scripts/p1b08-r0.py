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


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


ALLOWED_RGB = set()
for _shades in PALETTE.values():
    for _hex in _shades:
        _rgba = hex_to_rgba(_hex)
        ALLOWED_RGB.add(_rgba[:3])


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img, x0, x1, y, c):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, c)


def vline(img, x, y0, y1, c):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, c)


def rect(img, x0, y0, x1, y1, c):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=c)


def stamp_grid(img, ox, oy, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                put(img, ox + dx, oy + dy, cmap[ch])


def is_boundary(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_crescent_handbellows_organ():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Shorthands
    A0, A1 = col("asphalt", 0), col("asphalt", 1)
    G0, G1, G2, G3, G4, G5 = [col("yellow", i) for i in range(6)]
    N0, N1, N2, N3, N4, N5 = [col("navy", i) for i in range(6)]
    C3, C6 = col("cream", 3), col("cream", 6)
    W0, W2, W4 = col("wood", 0), col("wood", 2), col("wood", 4)

    # 1. Soft opaque contact shadows under the two resting crescent corners + faint arch shadow
    hline(img, 4, 11, 28, A1)
    hline(img, 5, 10, 28, A0)
    hline(img, 3, 12, 29, A1)
    hline(img, 5, 10, 29, A0)
    hline(img, 5, 10, 30, A1)

    hline(img, 20, 27, 28, A1)
    hline(img, 21, 26, 28, A0)
    hline(img, 19, 28, 29, A1)
    hline(img, 21, 26, 29, A0)
    hline(img, 21, 26, 30, A1)

    hline(img, 12, 19, 29, A1)
    hline(img, 14, 17, 29, A0)

    # 2. Three broad folds of midnight-blue bellows (x = 7..24, y = 6..26)
    # Fold 1: x=8..12 (peak 10..11), Valley 1: x=13
    # Fold 2: x=14..17 (peak 15..16), Valley 2: x=18
    # Fold 3: x=19..23 (peak 20..21)
    top_y = {
        8: 7, 9: 7, 10: 6, 11: 6, 12: 7,
        13: 8,
        14: 7, 15: 6, 16: 6, 17: 7,
        18: 8,
        19: 7, 20: 6, 21: 6, 22: 7, 23: 7,
    }
    bot_y = {
        8: 26, 9: 26, 10: 26, 11: 26, 12: 25,
        13: 25,
        14: 25, 15: 26, 16: 26, 17: 25,
        18: 25,
        19: 25, 20: 26, 21: 26, 22: 26, 23: 26,
    }

    for x in range(8, 24):
        ty = top_y[x]
        by = bot_y[x]
        put(img, x, ty, N0)
        put(img, x, by, N0)

        for y in range(ty + 1, by):
            # 3/4 Top plane of bellows: y <= 13 (about 36% of bellows height)
            if y <= 13:
                if x in (13, 18):
                    c = N1 if y >= 11 else N2
                elif x in (9, 10, 14, 15, 19, 20):
                    if y == 13:
                        c = N5
                    elif x in (10, 15) and y <= 12:
                        c = N5
                    else:
                        c = N4
                elif x in (11, 16, 21):
                    c = N5 if y == 13 else N4
                else:
                    c = N4 if (y == 13 and x != 23) else (N2 if x == 23 else N3)
                put(img, x, y, c)
            else:
                # Front pleated face of the 3 broad folds (y = 14..by-1)
                rib_hi = (y in (16, 19, 22))
                rib_lo = (y in (17, 20, 23))
                if x in (13, 18):
                    c = N0 if (y % 3 == 0 or y >= 23) else N1
                elif x in (8, 9):
                    c = N4 if (x == 9 and y < 23) else N3
                    if x == 9 and rib_hi:
                        c = N5
                elif x in (10, 11):
                    c = N3
                    if x == 10 and rib_hi:
                        c = N4
                    elif x == 11 and rib_lo:
                        c = N2
                    if y >= 24:
                        c = N2
                elif x == 12:
                    c = N1 if (rib_lo or y >= 24) else N2
                elif x == 14:
                    c = N5 if rib_hi and y <= 19 else N4
                    if y >= 24:
                        c = N3
                elif x in (15, 16):
                    c = N3
                    if x == 15 and rib_hi:
                        c = N4
                    elif x == 16 and rib_lo:
                        c = N2
                    if y >= 24:
                        c = N2
                elif x == 17:
                    c = N1 if (rib_lo or y >= 24) else N2
                elif x == 19:
                    c = N4 if (rib_hi or y <= 16) else N3
                elif x in (20, 21):
                    c = N3 if x == 20 else N2
                    if x == 20 and rib_lo:
                        c = N2
                    elif x == 21 and (rib_lo or y >= 23):
                        c = N1
                else:
                    c = N1
                put(img, x, y, c)

    # Small leather side pull-loop peeking on far left (x=0..1, y=14..18)
    put(img, 0, 15, W0)
    put(img, 0, 16, W0)
    put(img, 0, 17, W0)
    put(img, 1, 14, W0)
    put(img, 1, 18, W0)

    # 3. Gold crescent endplates framing left and right ends, resting on lower corners
    crescent_spans = {
        3: (7, 10),
        4: (5, 11),
        5: (4, 11),
        6: (3, 10),
        7: (3, 9),
        8: (2, 9),
        9: (2, 8),
        10: (2, 8),
        11: (1, 8),
        12: (1, 7),
        13: (1, 7),
        14: (1, 7),
        15: (1, 7),
        16: (1, 7),
        17: (1, 7),
        18: (1, 7),
        19: (1, 8),
        20: (2, 8),
        21: (2, 8),
        22: (2, 9),
        23: (3, 9),
        24: (3, 10),
        25: (4, 11),
        26: (5, 11),
        27: (5, 10),
        28: (6, 10),
    }

    left_mask = set()
    right_mask = set()
    for y, (x0, x1) in crescent_spans.items():
        for x in range(x0, x1 + 1):
            left_mask.add((x, y))
            right_mask.add((31 - x, y))

    # Render Left Gold Crescent (with 3/4 top bevel plane y=4..10 + front face y=11..27)
    for (x, y) in left_mask:
        if is_boundary(left_mask, x, y):
            put(img, x, y, G0)
        else:
            if y <= 5:
                c = G5
            elif y <= 9:
                c = G5 if x <= 4 else G4
            elif y == 10:
                # Front-top ridge separating top plane from vertical crescent face
                c = G5
            elif y <= 19:
                c = G4 if x <= 3 else G3
            elif y <= 24:
                c = G3 if x <= 4 else G2
            else:
                c = G2 if x <= 6 else G1
            put(img, x, y, c)

    # Organ sound vents / grille slots on left crescent front face
    vline(img, 3, 13, 17, G0)
    put(img, 4, 13, G5)
    vline(img, 5, 12, 18, G0)
    put(img, 6, 12, G5)

    # Leather strap tab pixel inside loop
    put(img, 1, 15, W4)
    put(img, 1, 16, W2)
    put(img, 1, 17, W0)

    # Render Right Gold Crescent (with 3/4 top bevel plane y=4..10 + shaded outer curve)
    for (x, y) in right_mask:
        if is_boundary(right_mask, x, y):
            put(img, x, y, G0)
        else:
            if y <= 5:
                c = G5 if x <= 23 else G4
            elif y <= 9:
                c = G4 if x <= 26 else G3
            elif y == 10:
                c = G5 if x <= 25 else G4
            elif y <= 19:
                if x >= 29:
                    c = G1
                elif x == 28:
                    c = G2
                else:
                    c = G3
            elif y <= 24:
                c = G2 if x <= 26 else G1
            else:
                c = G1
            put(img, x, y, c)

    # Small pearl organ buttons set into right gold crescent face
    for by_btn, bx_btn in ((13, 26), (16, 27), (19, 26)):
        put(img, bx_btn, by_btn, C6)
        put(img, bx_btn + 1, by_btn, C3)
        put(img, bx_btn, by_btn + 1, G0)

    return img


def draw_wizard_slipper_mailbox():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    A0, A1 = col("asphalt", 0), col("asphalt", 1)
    G0, G1, G2, G3, G4, G5 = [col("yellow", i) for i in range(6)]
    PW0 = col("ink", 0)
    PW1 = col("ink", 1)
    PW2 = col("ink", 2)
    PW3 = col("rooftile", 1)
    PW4 = col("pink", 1)
    PW5 = col("pink", 2)
    PW6 = col("pink", 3)
    CR4, CR6 = col("cream", 4), col("cream", 6)
    RED3 = col("red", 3)

    # 1. Ground contact shadow under flat sole
    hline(img, 5, 29, 29, A0)
    hline(img, 4, 30, 30, A1)
    hline(img, 7, 27, 30, A0)

    # 2. Flat gold sole (3/4 top welt visible at y=25..26 + flat vertical edge y=27..29)
    hline(img, 6, 28, 29, G0)
    for x in range(6, 29):
        if x <= 14:
            c_top, c_mid, c_low = G5, G3, G2
        elif x <= 22:
            c_top, c_mid, c_low = G4, G3, G2
        else:
            c_top, c_mid, c_low = G3, G2, G1
        put(img, x, 26, c_top)
        put(img, x, 27, c_mid)
        put(img, x, 28, c_low)

    # Projecting 3/4 gold welt at front-left toe bend and rear-right heel
    put(img, 5, 25, G0)
    put(img, 6, 24, G0)
    put(img, 6, 25, G5)
    put(img, 7, 25, G5)
    vline(img, 5, 26, 28, G0)
    put(img, 28, 25, G3)
    vline(img, 29, 25, 28, G0)
    put(img, 28, 24, G0)
    # Subtle gold welt stitch accents
    for sx in (9, 13, 17, 21, 25):
        put(img, sx, 26, G5 if sx < 20 else G4)

    # 3. Purple wooden slipper mask (broad heel block + vamp + high curled toe arching over heel)
    wood_spans = {
        2: [(9, 15)],
        3: [(7, 17)],
        4: [(5, 18)],
        5: [(4, 19)],
        6: [(4, 9), (14, 19)],
        7: [(3, 8), (14, 19)],
        8: [(3, 8), (15, 18)],
        9: [(3, 7)],
        10: [(3, 7), (16, 25)],
        11: [(3, 7), (15, 26)],
        12: [(2, 7), (14, 27)],
        13: [(2, 7), (14, 27)],
        14: [(2, 8), (14, 27)],
        15: [(2, 8), (12, 28)],
        16: [(2, 9), (10, 28)],
        17: [(2, 28)],
        18: [(2, 28)],
        19: [(2, 28)],
        20: [(3, 28)],
        21: [(3, 28)],
        22: [(4, 28)],
        23: [(5, 28)],
        24: [(6, 28)],
        25: [(7, 27)],
    }

    wood_mask = set()
    for y, segs in wood_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                wood_mask.add((x, y))

    for (x, y) in wood_mask:
        if is_boundary(wood_mask, x, y):
            put(img, x, y, PW0)
            continue

        # A. High curled toe arch & spiral tip (y = 3..9)
        if y <= 9:
            if y == 3:
                c = PW6 if x <= 13 else PW5
            elif y == 4:
                c = PW6 if x <= 8 else (PW5 if x <= 14 else PW4)
            elif x <= 9:
                c = PW6 if x <= 5 else (PW5 if x <= 6 else PW3)
            else:
                # Curled spiral tip hanging high above the heel slot
                c = PW5 if y <= 6 and x <= 16 else (PW4 if x <= 17 else PW2)
            put(img, x, y, c)

        # B. Broad heel 3/4 wooden top deck / mailbox cap (y = 11..14, x >= 14)
        elif y <= 14 and x >= 14:
            if y == 14:
                # Front wooden bevel of the heel top plane
                c = PW6 if x <= 20 else (PW5 if x <= 24 else PW4)
            elif y == 12 and 17 <= x <= 24:
                # Carved horizontal wood grain seam across top lid
                c = PW3 if x >= 21 else PW4
            else:
                c = PW6 if (y == 11 and x <= 20) else (PW5 if x <= 23 else PW4)
            put(img, x, y, c)

        # C. Rising toe shaft on left (y = 10..16, x <= 9)
        elif y <= 16 and x <= 9:
            if x <= 4:
                c = PW6 if y <= 14 else PW5
            elif x == 5:
                c = PW4 if (y % 3 == 0) else PW5
            else:
                c = PW3 if x == 6 else PW2
            put(img, x, y, c)

        # D. Lower slipper vamp (3/4 top instep y=16..19, x=7..14) + Broad heel front face
        else:
            if x <= 14 and y <= 19:
                # 3/4 Top plane of the slipper vamp/instep
                if x <= 5:
                    c = PW6 if x <= 4 else PW5
                elif y <= 18:
                    c = PW6 if (y == 17 and 8 <= x <= 12) else PW5
                else:
                    c = PW4
            else:
                # Front face of vamp (x <= 13, y >= 20) and broad heel cylinder (x >= 14)
                if x <= 6:
                    c = PW5 if y <= 21 else PW4
                elif x <= 13:
                    c = PW4 if y <= 21 else (PW3 if y <= 23 else PW2)
                elif x <= 18:
                    c = PW4 if y <= 22 else PW3
                elif x <= 23:
                    c = PW3 if y <= 22 else PW2
                elif x <= 25:
                    c = PW2 if y <= 22 else PW1
                else:
                    c = PW1

                # Subtle wooden stave seams & horizontal grain lines
                if x in (13, 23) and 15 <= y <= 24:
                    c = PW2 if x == 13 else PW1
                elif x == 14 and 15 <= y <= 23:
                    c = PW5
                elif y in (21, 23) and 8 <= x <= 22 and x not in (13, 14):
                    if c == PW4:
                        c = PW3
                    elif c == PW3 and x >= 20:
                        c = PW2
            put(img, x, y, c)

    # 4. Letter slot cut horizontally into the broad heel (x = 16..25, y = 16..19)
    hline(img, 16, 25, 16, PW1)
    hline(img, 16, 25, 17, PW0)
    hline(img, 16, 25, 18, PW0)
    put(img, 15, 17, PW1)
    put(img, 15, 18, PW1)
    put(img, 26, 17, PW0)
    put(img, 26, 18, PW0)
    # Lit carved lower wooden lip of the cut slot
    hline(img, 16, 21, 19, PW6)
    hline(img, 22, 25, 19, PW5)

    # Corner of a parchment letter tucked into the left end of the cut slot
    put(img, 17, 18, CR6)
    put(img, 18, 18, CR6)
    put(img, 19, 18, CR4)
    put(img, 17, 19, CR6)
    put(img, 18, 19, RED3)
    put(img, 19, 19, CR4)

    # Wood plank nails on heel top lid
    put(img, 16, 12, G4)
    put(img, 25, 12, G3)

    return img


def draw_star_tipped_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    A0, A1 = col("asphalt", 0), col("asphalt", 1)
    G0, G1, G2, G3, G4, G5 = [col("yellow", i) for i in range(6)]
    V0 = col("ink", 0)
    V1 = col("ink", 1)
    V2 = col("ink", 2)
    V3 = col("rooftile", 1)
    V4 = col("concrete", 1)
    V5 = col("white", 0)
    V6 = col("white", 1)
    V7 = col("pink", 2)

    star_cmap = {
        "O": G0,
        "1": G1,
        "2": G2,
        "3": G3,
        "4": G4,
        "5": G5,
    }
    # 12x11 large 5-pointed star with 3/4 top-left bevel and 1px right-side extrusion
    star_rows = [
        ".....OO.....",
        "....O53O....",
        "....O541O...",
        "OOOO5543OOOO",
        ".O55443321O.",
        "..O544332O..",
        "..O443322O..",
        ".O543OO321O.",
        ".O43O..O321O",
        "O52O....O31O",
        "OO........OO",
    ]

    # 1. Ground contact shadows under far and near curved runners
    hline(img, 13, 24, 19, A0)
    hline(img, 12, 25, 20, A1)

    hline(img, 16, 27, 29, A0)
    hline(img, 15, 28, 30, A1)
    hline(img, 18, 25, 30, A0)

    # 2. Far Curved Golden Runner (x = 7..26, y = 10..19)
    far_runner_spans = {
        10: [(7, 9)],
        11: [(8, 10)],
        12: [(8, 11)],
        13: [(9, 12), (25, 26)],
        14: [(10, 14), (24, 26)],
        15: [(11, 16), (23, 26)],
        16: [(12, 25)],
        17: [(13, 24)],
        18: [(14, 23)],
        19: [(16, 21)],
    }
    far_mask = set()
    for y, segs in far_runner_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                far_mask.add((x, y))

    for (x, y) in far_mask:
        if is_boundary(far_mask, x, y):
            put(img, x, y, G0)
        else:
            # 3/4 Top rail surface vs shaded lower/right face
            if (x, y - 1) not in far_mask or is_boundary(far_mask, x, y - 1):
                c = G4 if x <= 20 else G3
            else:
                c = G2 if x <= 21 else G1
            put(img, x, y, c)

    # Far Five-Pointed Golden Star at front of far runner (ox=1, oy=1 -> x=1..12, y=1..11)
    stamp_grid(img, 1, 1, star_rows, star_cmap)
    # Seamless gold join where far runner rises into the base of the far star
    put(img, 8, 9, G3)
    put(img, 9, 9, G2)
    put(img, 8, 10, G3)
    put(img, 9, 10, G2)
    put(img, 9, 11, G3)

    # 3. Golden Crossbars & Far Saddle Struts bridging the two runners
    for step in range(9):
        cx = 13 + (step * 3) // 8
        cy = 16 + step
        put(img, cx - 1, cy, G0)
        put(img, cx, cy, G3)
        put(img, cx + 1, cy, G2)
        put(img, cx + 2, cy, G0)

        rx = 22 + (step * 3) // 8
        ry = 17 + step
        put(img, rx - 1, ry, G0)
        put(img, rx, ry, G3)
        put(img, rx + 1, ry, G1)
        put(img, rx + 2, ry, G0)

    # Far golden mounting posts under saddle
    rect(img, 15, 13, 17, 16, G0)
    vline(img, 16, 13, 16, G3)
    rect(img, 22, 13, 24, 16, G0)
    vline(img, 23, 13, 16, G2)

    # 4. Violet Saddle Seat straddling both runners (x = 15..29, y = 6..22)
    saddle_spans = {
        6: [(25, 28)],
        7: [(24, 29)],
        8: [(16, 19), (23, 29)],
        9: [(15, 29)],
        10: [(15, 29)],
        11: [(15, 29)],
        12: [(15, 29)],
        13: [(15, 29)],
        14: [(16, 28)],
        15: [(16, 27)],
        16: [(17, 26)],
        17: [(17, 26)],
        18: [(17, 25)],
        19: [(17, 25)],
        20: [(18, 25)],
        21: [(18, 24)],
        22: [(19, 23)],
    }
    saddle_mask = set()
    for y, segs in saddle_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                saddle_mask.add((x, y))

    for (x, y) in saddle_mask:
        if is_boundary(saddle_mask, x, y):
            put(img, x, y, V0)
            continue

        # Raised rear cantle rim & back curve (x >= 25, y <= 13)
        if y <= 8 and x >= 24:
            c = V6 if x <= 27 else V5
        # Raised front pommel swell (x <= 19, y <= 12)
        elif y <= 11 and x <= 18:
            c = V6 if (y <= 10 and x <= 17) else V7
        # Broad 3/4 contoured saddle top seat plane (y = 9..14, x = 16..26)
        elif y <= 14 and x <= 26:
            if y == 10:
                c = V6 if x <= 23 else V5
            elif y == 14:
                # Ridge separating 3/4 top seat plane from vertical draping saddle skirt
                c = V6 if x <= 22 else V5
            elif (x + y) % 4 == 0 and 19 <= x <= 24:
                # Subtle quilted saddle top texture
                c = V4
            else:
                c = V7 if x <= 20 else V5
        # Outer right back of cantle (x >= 27, y = 9..14)
        elif x >= 27:
            c = V2 if x == 27 else V1
        # Draping near violet saddle flap / skirt (y = 15..21)
        else:
            if y == 20 or (y == 21 and 19 <= x <= 23):
                # Gold trim piping along lower saddle skirt border
                c = G4 if x <= 21 else G3
            elif x <= 19:
                c = V4 if y <= 17 else V3
            elif x <= 22:
                c = V3 if y <= 18 else V2
            else:
                c = V2 if y <= 17 else V1

        put(img, x, y, c)

    # Gold pommel cap stud & cinch buckle on the violet saddle
    put(img, 17, 9, G5)
    put(img, 21, 16, G4)
    put(img, 21, 17, G3)
    vline(img, 21, 18, 20, V1)

    # 5. Near Golden Struts connecting underside of violet saddle down to Near Runner
    for sx_base, sy_top in ((18, 21), (24, 20)):
        for dy_s in range(6):
            sy = sy_top + dy_s
            put(img, sx_base - 1, sy, G0)
            put(img, sx_base, sy, G4 if sx_base == 18 else G3)
            put(img, sx_base + 1, sy, G2)
            put(img, sx_base + 2, sy, G0)

    # 6. Near Curved Golden Runner (x = 9..30, y = 22..29)
    near_runner_spans = {
        22: [(9, 11)],
        23: [(10, 12), (29, 30)],
        24: [(10, 13), (28, 30)],
        25: [(11, 15), (27, 30)],
        26: [(12, 18), (25, 29)],
        27: [(13, 28)],
        28: [(15, 27)],
        29: [(17, 25)],
    }
    near_mask = set()
    for y, segs in near_runner_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                near_mask.add((x, y))

    for (x, y) in near_mask:
        if is_boundary(near_mask, x, y):
            put(img, x, y, G0)
        else:
            if (x, y - 1) not in near_mask or is_boundary(near_mask, x, y - 1):
                c = G5 if x <= 20 else G4
            else:
                c = G3 if x <= 19 else (G2 if x <= 24 else G1)
            put(img, x, y, c)

    # 7. Near Five-Pointed Golden Star rising at front of near runner (ox=3, oy=13 -> x=3..14, y=13..23)
    stamp_grid(img, 3, 13, star_rows, star_cmap)
    # Seamless gold join where near runner rises into the base of the near star
    put(img, 10, 21, G3)
    put(img, 11, 21, G2)
    put(img, 10, 22, G4)
    put(img, 11, 22, G3)
    put(img, 11, 23, G3)

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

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
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-crescent-handbellows-organ": draw_crescent_handbellows_organ(),
        "fa-wizard-slipper-mailbox": draw_wizard_slipper_mailbox(),
        "fa-star-tipped-rocker": draw_star_tipped_rocker(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()