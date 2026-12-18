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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def stamp_pattern(img, ox, oy, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, ox + dx, oy + dy, cmap[ch])


def draw_crescent_pasta_basket():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = PAL["yellow"]
    O = PAL["orange"]
    W = PAL["wood"]
    C = PAL["cedar"]
    A = PAL["asphalt"]
    P = PAL["pavement"]

    # Soft opaque contact shadow beneath oval willow basket
    hspan(img, 5, 26, 15, P[0])
    hspan(img, 7, 24, 15, A[0])
    px(img, 4, 14, P[0])
    px(img, 5, 14, P[0])
    px(img, 26, 14, P[0])
    px(img, 27, 14, P[0])

    # Back oval rim and shaded inner willow cavity (3/4 top opening)
    draw.ellipse([2, 4, 29, 11], fill=W[1], outline=W[0])
    for x in range(3, 29):
        for y in range(5, 8):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (r, g, b) == W[1][:3]:
                if y == 5 or x in (3, 4, 27, 28):
                    shade = C[4] if x < 12 else (C[3] if x < 21 else C[2])
                    px(img, x, y, shade)

    # Background mound of broad bow-tie pasta filling the basket interior
    mound_top = {
        4: 6, 5: 5, 6: 5, 7: 4, 8: 4, 9: 4, 10: 3, 11: 3,
        12: 3, 13: 3, 14: 3, 15: 3, 16: 3, 17: 3, 18: 3, 19: 3,
        20: 3, 21: 3, 22: 4, 23: 4, 24: 4, 25: 5, 26: 5, 27: 6,
    }
    for x, ty in mound_top.items():
        px(img, x, ty, Y[0])
        for y in range(ty + 1, 11):
            base_idx = 4 if (x < 15 and y < ty + 3) else (3 if x < 22 else 2)
            fold = ((x * 3 + y * 2) % 4)
            if fold == 0:
                col = O[2] if y > 6 else Y[1]
            elif fold == 1:
                col = Y[max(1, base_idx - 1)]
            else:
                col = Y[base_idx]
            px(img, x, y, col)

    # Secondary smaller pasta bows tucked into the mound behind the hero bows
    mini_bow = [
        "OO..OO",
        "O4332O",
        ".O23O.",
        "O3221O",
    ]
    mini_map = {"O": Y[0], "1": Y[1], "2": Y[2], "3": Y[3], "4": Y[4]}
    stamp_pattern(img, 9, 4, mini_bow, mini_map)
    stamp_pattern(img, 17, 4, mini_bow, mini_map)
    stamp_pattern(img, 13, 6, mini_bow, mini_map)

    # Shallow oval willow basket low front rim and woven front wall
    def rim_y(x):
        if x in (2, 29):
            return 7
        if x in (3, 4, 27, 28):
            return 8
        if x in (5, 6, 7, 8, 23, 24, 25, 26):
            return 9
        return 10

    def bot_y(x):
        if x in (2, 29):
            return 9
        if x in (3, 28):
            return 11
        if x in (4, 5, 26, 27):
            return 12
        if x in (6, 7, 8, 23, 24, 25):
            return 13
        return 14

    for x in range(2, 30):
        ry = rim_y(x)
        by = bot_y(x)

        # Dark crevice directly behind the front rim
        if 4 <= x <= 27:
            px(img, x, ry - 1, W[0])

        # Braided willow rim
        if x in (2, 29):
            px(img, x, ry, W[0])
        else:
            twist = ((x + 1) // 2) % 2
            if x < 12:
                rim_col = C[5] if twist == 0 else C[4]
            elif x < 21:
                rim_col = C[4] if twist == 0 else C[3]
            else:
                rim_col = C[3] if twist == 0 else C[2]
            px(img, x, ry, rim_col)

        # Woven willow front wall
        for y in range(ry + 1, by):
            if x in (2, 29) or (x in (3, 28) and y >= by - 1):
                px(img, x, y, W[0])
                continue
            if y == ry + 1:
                # Under-rim shadow groove
                g_col = C[2] if x < 12 else (C[1] if x < 22 else W[2])
                px(img, x, y, g_col)
            else:
                weave = ((x + (y % 2) * 2) // 2) % 2
                stake = (x in (6, 10, 14, 18, 22, 26))
                if stake:
                    col = C[2] if x < 16 else C[1]
                elif x < 11:
                    col = C[4] if weave == 0 else C[3]
                elif x < 21:
                    col = C[3] if weave == 0 else C[2]
                else:
                    col = C[2] if weave == 0 else C[1]
                px(img, x, y, col)

        # Basket bottom outline
        px(img, x, by, W[0])

    # Three prominent pinched golden bow-ties breaking the outline above the low front rim
    bow_left = [
        ".OO..OO.",
        "O55OO43O",
        ".O4243O.",
        "O543232O",
        "O43OO32O",
        ".OO..OO.",
    ]
    bow_center = [
        ".OO..OO.",
        "O55OO44O",
        ".O5253O.",
        "O543242O",
        "O43OO32O",
        ".OO..OO.",
    ]
    bow_right = [
        ".OO..OO.",
        "O44OO32O",
        ".O4232O.",
        "O432131O",
        "O32OO21O",
        ".OO..OO.",
    ]
    bow_map = {
        "O": Y[0],
        "1": Y[1],
        "2": Y[2],
        "3": Y[3],
        "4": Y[4],
        "5": Y[5],
    }

    stamp_pattern(img, 3, 4, bow_left, bow_map)
    stamp_pattern(img, 12, 2, bow_center, bow_map)
    stamp_pattern(img, 21, 4, bow_right, bow_map)

    return img


def draw_fan_of_cork_soles():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    N = PAL["navy"]
    I = PAL["ink"]
    R = PAL["red"]
    M = PAL["maple"]
    C = PAL["cedar"]
    K = PAL["cream"]

    # Contact shadow under low indigo mat
    hspan(img, 3, 28, 15, I[0])
    px(img, 2, 14, I[0])
    px(img, 29, 14, I[0])

    # Low woven indigo mat in 3/4 perspective (y=5..14)
    hspan(img, 4, 27, 5, N[0])
    for y in range(6, 13):
        x0 = 3 if y == 6 else 2
        x1 = 28 if y == 6 else 29
        px(img, x0, y, N[0])
        px(img, x1, y, N[0])

        # Short side fringe ticks
        if y in (8, 10, 12):
            px(img, 1, y, N[3] if y == 8 else N[2])
            px(img, 30, y, N[1])

        for x in range(x0 + 1, x1):
            if y == 6:
                col = N[4] if x < 14 else N[3]
            else:
                reed = ((x // 2) + y) % 2
                if x < 9 and y < 10:
                    col = N[4] if reed == 0 else N[3]
                elif x > 23:
                    col = N[2] if reed == 0 else N[1]
                else:
                    col = N[3] if reed == 0 else N[2]
            px(img, x, y, col)

    # Low mat front edge thickness (y=13..14)
    px(img, 2, 13, N[0])
    for x in range(3, 29):
        px(img, x, 13, N[2] if x < 14 else N[1])
    px(img, 29, 13, N[0])
    hspan(img, 3, 28, 14, N[0])

    # Cast shadows of the three fanning cork sandals on the indigo mat
    for x in range(4, 10):
        px(img, x, 13, N[0])
    for x in range(14, 19):
        px(img, x, 13, N[0])
    for x in range(25, 29):
        px(img, x, 13, N[0])
    for y in range(7, 12):
        px(img, 10 if y < 9 else 9, y, N[1])
        px(img, 19, y, N[1])

    cmap = {
        "M": M[0],
        "r": R[1],
        "R": R[2],
        "S": R[3],
        "H": R[4],
        "L": R[5],
        "O": C[0],
        "1": C[1],
        "2": C[2],
        "3": C[3],
        "4": C[4],
        "5": C[5],
        "6": C[6],
        "p": K[4],
        "P": K[5],
    }

    # Left sandal fanning heel-first toward front-left (x=2..11, y=2..12)
    sandal_left = [
        ".....MMMM.",
        "....MLLSHM",
        "...MLHHSRM",
        "...MHSMLrM",
        "..OM33pMrM",
        ".OPPPp63O.",
        "OP55p63O..",
        "OPPPp42O..",
        "O64432O...",
        "O4332O....",
        ".OOOO.....",
    ]
    stamp_pattern(img, 2, 2, sandal_left, cmap)
    # Fix inner strap arch outline on left sandal row 3 (y=5)
    px(img, 7, 5, M[0])
    px(img, 8, 5, M[0])

    # Center sandal pointing heel-first straight forward (x=12..19, y=1..12)
    sandal_center = [
        "..MMMM..",
        ".MLLHSM.",
        "MLHHSSRM",
        "MHSMMRrM",
        "MSM22MrM",
        ".OpPP6O.",
        ".OPPp6O.",
        ".OP55pO.",
        ".OPPPpO.",
        ".O6443O.",
        ".O4332O.",
        "..OOOO..",
    ]
    stamp_pattern(img, 12, 1, sandal_center, cmap)

    # Right sandal fanning heel-first toward front-right (x=20..29, y=2..12)
    sandal_right = [
        ".MMMM.....",
        "MHSSRM....",
        "MHSRRrM...",
        "MSRMMyrM..",
        "MRMp22MO..",
        ".O5Pppp6O.",
        "..O5P55p6O",
        "..O54pp66O",
        "...O54332O",
        "....O4221O",
        ".....OOOO.",
    ]
    cmap_right = dict(cmap)
    cmap_right["y"] = M[0]
    stamp_pattern(img, 20, 2, sandal_right, cmap_right)

    return img


def draw_strawberry_milk_churn():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    I = PAL["ink"]
    A = PAL["asphalt"]
    R = PAL["red"]
    M = PAL["maple"]
    O = PAL["orange"]
    P = PAL["pink"]
    F = PAL["foliage"]
    K = PAL["cream"]

    # Soft opaque contact shadow under tapered base
    hspan(img, 9, 22, 30, A[0])
    hspan(img, 11, 20, 30, I[0])
    hspan(img, 7, 24, 29, A[0])
    hspan(img, 8, 23, 29, I[0])
    hspan(img, 9, 22, 28, I[0])

    # Two thick cream side grips with open loop holes (y=11..18)
    left_grip = [
        ".OOOO.",
        "O66655",
        "O65OOO",
        "O64O..",
        "O54O..",
        "O53OOO",
        "O33322",
        ".OOOO.",
    ]
    right_grip = [
        ".OOOO.",
        "44443O",
        "OOO43O",
        "..O32O",
        "..O32O",
        "OOO21O",
        "22111O",
        ".OOOO.",
    ]
    grip_map = {
        "O": K[0],
        "1": K[1],
        "2": K[2],
        "3": K[3],
        "4": K[4],
        "5": K[5],
        "6": K[6],
    }
    stamp_pattern(img, 1, 11, left_grip, grip_map)
    stamp_pattern(img, 25, 11, right_grip, grip_map)

    # Squat red milk churn body tapering smoothly toward its base (y=8..28)
    row_spans = {
        8: (7, 24),
        9: (7, 24),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (8, 23),
        20: (8, 23),
        21: (8, 23),
        22: (9, 22),
        23: (9, 22),
        24: (9, 22),
        25: (10, 21),
        26: (10, 21),
        27: (11, 20),
        28: (13, 18),
    }

    body_set = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            body_set.add((x, y))

    for y, (x0, x1) in row_spans.items():
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            is_outline = (
                x == x0
                or x == x1
                or (x, y + 1) not in body_set
            )
            if is_outline:
                px(img, x, y, M[0])
                continue

            u = (x - x0) / float(span)
            # Cylindrical top-left lit red enamel ramp
            if u < 0.15:
                idx = 3 if y < 22 else 2
                col = R[idx]
            elif u < 0.34:
                idx = 5 if y <= 17 else 4
                col = R[idx]
            elif u < 0.56:
                idx = 4 if y <= 16 else 3
                col = R[idx]
            elif u < 0.76:
                idx = 3 if y <= 15 else 2
                col = R[idx]
            elif u < 0.90:
                col = R[1]
            else:
                col = M[1]

            # Molded 3/4 curved churn belly hoop
            hoop_y = 15 + int(round(1.7 * math.sin(math.pi * min(1.0, max(0.0, (x - 6) / 19.0)))))
            if y == hoop_y:
                col = R[5] if u < 0.42 else (R[4] if u < 0.72 else R[2])
            elif y == hoop_y + 1:
                col = R[2] if u < 0.45 else (R[1] if u < 0.78 else M[1])

            # Molded lower base foot ring
            base_y = 25 + int(round(1.0 * math.sin(math.pi * min(1.0, max(0.0, (x - 10) / 11.0)))))
            if y == base_y and 11 <= x <= 20:
                col = R[4] if u < 0.45 else (R[3] if u < 0.75 else R[1])

            px(img, x, y, col)

    # Glossy enamel specular highlight on upper-left shoulder
    px(img, 9, 13, P[5])
    px(img, 10, 13, P[5])
    px(img, 9, 14, P[5])

    # Subtle strawberry-milk seed dimples across the tapered belly
    seed_pts = [(11, 19), (15, 20), (19, 19), (13, 23), (17, 23)]
    for sx, sy in seed_pts:
        px(img, sx, sy, O[5] if sx <= 15 else O[4])
        px(img, sx, sy - 1, R[2] if sx <= 15 else R[1])

    # Green leaf-lobed lid covering top 3/4 plane (y=3..14)
    lid_rows = {
        3: [(11, 20)],
        4: [(8, 23)],
        5: [(6, 25)],
        6: [(5, 26)],
        7: [(5, 26)],
        8: [(5, 26)],
        9: [(5, 7), (9, 22), (24, 26)],
        10: [(5, 7), (8, 11), (13, 18), (20, 23), (24, 26)],
        11: [(8, 11), (13, 18), (20, 23)],
        12: [(8, 11), (13, 18), (20, 23)],
        13: [(9, 10), (14, 17), (21, 22)],
        14: [(15, 16)],
    }

    lid_set = set()
    for y, segs in lid_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                lid_set.add((x, y))

    # Cast shadow from overhanging leaf lobes onto the red churn shoulder
    for (x, y) in lid_set:
        if y >= 8 and (x, y + 1) not in lid_set and (x, y + 1) in body_set:
            px(img, x, y + 1, M[0] if x > 14 else R[0])

    # Render leaf-lobed lid with dark foliage[0] outline and radial leaf shading
    for (x, y) in sorted(lid_set):
        is_edge = (
            (x - 1, y) not in lid_set
            or (x + 1, y) not in lid_set
            or (x, y - 1) not in lid_set
            or (x, y + 1) not in lid_set
        )
        if is_edge:
            px(img, x, y, F[0])
            continue

        # Base top-left lit green dome + leaf lobe planes
        if x <= 11 and y <= 8:
            col = F[6] if (x + y <= 16) else F[5]
        elif x <= 16 and y <= 9:
            col = F[5] if x <= 14 else F[4]
        elif x <= 12:
            col = F[5] if x == 10 else F[4]
        elif x <= 18:
            col = F[5] if x == 15 else (F[4] if x <= 16 else F[3])
        elif x <= 22:
            col = F[4] if (x == 21 and y <= 11) else F[3]
        else:
            col = F[2] if y >= 8 else F[3]

        # Radial leaf crease lines leading to the notches between lobes
        if (x == 8 and y in (7, 8)) or (x == 12 and y in (8, 9)):
            col = F[2]
        elif (x == 19 and y in (8, 9)) or (x == 23 and y in (7, 8)):
            col = F[1]

        px(img, x, y, col)

    # Contact shadow of cream knob on the center of the green lid
    for kx in range(14, 18):
        px(img, kx, 7, F[1])
    px(img, 18, 6, F[1])
    px(img, 19, 5, F[2])

    # Plump cream knob crowning the green leaf-lobed lid (x=13..18, y=1..6)
    knob_rows = [
        ".OOOO.",
        "O6654O",
        "O6553O",
        "O4332O",
        ".O32O.",
        ".OOOO.",
    ]
    stamp_pattern(img, 13, 1, knob_rows, grip_map)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-crescent-pasta-basket", (32, 16), draw_crescent_pasta_basket()),
        ("fa-market-fan-of-cork-soles", (32, 16), draw_fan_of_cork_soles()),
        ("fa-market-strawberry-milk-churn", (32, 32), draw_strawberry_milk_churn()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()