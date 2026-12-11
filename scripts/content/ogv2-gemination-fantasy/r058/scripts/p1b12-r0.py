import math
import os
from pathlib import Path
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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def is_boundary(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_wave_runner_cradle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    navy = PAL["navy"]
    white = PAL["white"]
    cream = PAL["cream"]
    blue = PAL["blue"]

    # 1. Soft opaque contact shadows under back and front rockers
    hline(img, 3, 8, 20, asphalt[1])
    hline(img, 4, 7, 20, asphalt[0])
    hline(img, 39, 44, 20, asphalt[1])
    hline(img, 40, 43, 20, asphalt[0])

    hline(img, 6, 41, 28, asphalt[1])
    hline(img, 8, 39, 29, asphalt[1])
    hline(img, 12, 35, 29, asphalt[0])
    hline(img, 12, 35, 30, asphalt[1])
    hline(img, 17, 30, 30, asphalt[0])

    # 2. Back navy wave-shaped rocker (protrudes left & right in 3/4 view)
    back_rocker = set()
    left_back_cols = {
        1: range(14, 17),
        2: range(12, 19),
        3: range(11, 20),
        4: range(11, 20),
        5: list(range(11, 15)) + list(range(16, 20)),
        6: [12, 13] + list(range(16, 21)),
        7: range(15, 21),
        8: range(15, 21),
        9: range(15, 21),
    }
    for x, ys in left_back_cols.items():
        for y in ys:
            back_rocker.add((x, y))
            back_rocker.add((47 - x, y))
    for x in range(10, 38):
        for y in range(16, 21):
            back_rocker.add((x, y))

    for x, y in back_rocker:
        if is_boundary(back_rocker, x, y):
            px(img, x, y, navy[0])
        else:
            if (x, y - 2) not in back_rocker:
                px(img, x, y, navy[4] if x < 24 else navy[3])
            elif y >= 18:
                px(img, x, y, navy[1])
            else:
                px(img, x, y, navy[3] if x < 24 else navy[2])
    px(img, 3, 12, navy[5])
    px(img, 4, 12, navy[5])
    px(img, 43, 12, navy[4])

    # 3. White plank cradle upper shell (back wall + left headboard + right footboard)
    cradle_mask = set()
    for x in range(7, 41):
        if x in (7, 40):
            y0, y1 = 8, 21
        elif x in (8, 39):
            y0, y1 = 6, 22
        elif x in (9, 38):
            y0, y1 = 5, 23
        elif x in (10, 37):
            y0, y1 = 4, 23
        elif x in (11, 12, 13, 34, 35, 36):
            y0, y1 = 4, 24
        else:
            y0, y1 = 3, 24
        for y in range(y0, y1 + 1):
            cradle_mask.add((x, y))

    for x, y in cradle_mask:
        if is_boundary(cradle_mask, x, y):
            px(img, x, y, white[0])
        else:
            px(img, x, y, white[4] if x < 26 else white[3])

    # Back wall top rim thickness (3/4 top plane) and inner back plank wall
    for x in range(11, 37):
        top_y = 3 if 14 <= x <= 33 else 4
        px(img, x, top_y, white[0])
        px(img, x, top_y + 1, white[6] if x < 28 else white[5])
        px(img, x, top_y + 2, white[5] if x < 28 else white[4])
        for y in range(top_y + 3, 11):
            px(img, x, y, white[4] if x < 25 else white[3])
        px(img, x, 7, white[2])

    # Left headboard & right footboard 3/4 top bevels
    for x, top_y in [(8, 6), (9, 5), (10, 4)]:
        for y in range(top_y + 1, 13):
            px(img, x, y, white[6] if x == 8 else white[5])
    for x, top_y in [(37, 4), (38, 5), (39, 6)]:
        for y in range(top_y + 1, 13):
            px(img, x, y, white[4] if x < 39 else white[3])

    # Inner cradle recess border lines
    vline(img, 10, 5, 13, white[1])
    vline(img, 37, 5, 13, white[0])

    # 4. Cream pillow/mattress sheet at left head of cradle cavity
    draw.rectangle([11, 8, 17, 14], fill=cream[5], outline=cream[1])
    hline(img, 12, 15, 9, cream[6])
    hline(img, 12, 14, 10, cream[6])
    vline(img, 15, 9, 13, cream[4])
    vline(img, 16, 9, 13, cream[3])

    # 5. Folded blue quilt rising above the low front rim
    quilt_mask = set()
    for x in range(15, 37):
        y_top = 7 if 16 <= x <= 34 else 8
        for y in range(y_top, 16):
            quilt_mask.add((x, y))

    for x, y in quilt_mask:
        if is_boundary(quilt_mask, x, y):
            px(img, x, y, blue[0])
        else:
            if x <= 18:
                # Thick turned-back fold cuff on left
                px(img, x, y, blue[5] if (x <= 17 and y <= 11) else blue[4])
            elif x == 19:
                # Deep fold crease separating cuff from main quilt
                px(img, x, y, blue[1])
            else:
                # Main layered quilt body
                if y == 8:
                    px(img, x, y, blue[4] if x < 31 else blue[3])
                elif y == 10:
                    px(img, x, y, blue[2] if x < 30 else blue[1])
                elif y == 11:
                    px(img, x, y, blue[5] if x < 28 else blue[4])
                else:
                    px(img, x, y, blue[3] if x < 30 else blue[2])

    # Quilt puff highlights and stitch dimples
    for sx, sy in [(22, 9), (26, 9), (30, 9), (34, 9), (24, 12), (28, 12), (32, 12)]:
        px(img, sx, sy, blue[1])
        px(img, sx - 1, sy, blue[4])
    px(img, 16, 8, blue[5])
    px(img, 17, 8, blue[5])

    # 6. Low front rim & white horizontal plank front face (drawn over lower quilt edge)
    rim_top = {}
    for x in range(10, 38):
        if x in (10, 37):
            rim_top[x] = 11
        elif x in (11, 12, 35, 36):
            rim_top[x] = 12
        elif x in (13, 34):
            rim_top[x] = 13
        else:
            rim_top[x] = 14

    for x in range(7, 41):
        # Determine bottom of cradle at column x
        if x in (7, 40):
            y_bot = 21
        elif x in (8, 39):
            y_bot = 22
        elif x in (9, 10, 37, 38):
            y_bot = 23
        else:
            y_bot = 24

        if 10 <= x <= 37:
            rt = rim_top[x]
            px(img, x, rt, white[0])
            px(img, x, rt + 1, white[6] if x < 27 else white[5])
            y_start = rt + 2
        else:
            y_start = 12

        for y in range(y_start, y_bot):
            if (x, y) not in cradle_mask or is_boundary(cradle_mask, x, y):
                continue
            if y in (18, 21):
                px(img, x, y, white[1])
            else:
                if x < 18:
                    shade = white[5] if y < 18 else (white[4] if y < 21 else white[3])
                elif x < 31:
                    shade = white[4] if y < 18 else (white[3] if y < 21 else white[2])
                else:
                    shade = white[3] if y < 18 else white[2]
                px(img, x, y, shade)

    # Joinery seams for endboards and plank butt joints
    vline(img, 10, 12, 22, white[1])
    vline(img, 37, 12, 22, white[1])
    px(img, 19, 16, white[1])
    px(img, 19, 17, white[1])
    px(img, 30, 19, white[1])
    px(img, 30, 20, white[1])
    px(img, 22, 22, white[1])

    # 7. Front navy wave-shaped rocker carrying the white cradle
    front_rocker = set()
    left_front_cols = {
        2: range(20, 23),
        3: range(18, 25),
        4: range(17, 26),
        5: list(range(17, 21)) + list(range(22, 27)),
        6: [17, 18, 19] + list(range(22, 27)),
        7: [18, 19] + list(range(23, 28)),
        8: range(22, 28),
        9: range(22, 28),
        10: range(23, 28),
        11: range(23, 28),
    }
    for x, ys in left_front_cols.items():
        for y in ys:
            front_rocker.add((x, y))
            front_rocker.add((47 - x, y))

    for x in range(12, 36):
        if x in (12, 13, 14, 15, 32, 33, 34, 35):
            yb = 28
        else:
            yb = 29

        # Three sculpted wave crests along the rocker top
        if x in (15, 16, 23, 24, 31, 32):
            yt = 21
        elif x in (14, 17, 22, 25, 30, 33):
            yt = 22
        else:
            yt = 23

        for y in range(yt, yb + 1):
            front_rocker.add((x, y))

    for x, y in front_rocker:
        if is_boundary(front_rocker, x, y):
            px(img, x, y, navy[0])
        else:
            if (x, y - 2) not in front_rocker:
                px(img, x, y, navy[4] if x < 34 else navy[3])
            elif (x, y + 2) not in front_rocker:
                px(img, x, y, navy[1])
            else:
                px(img, x, y, navy[3] if x < 26 else navy[2])

    # Crisp wave crest highlights on curls and wave peaks
    for hx, hy in [(4, 18), (5, 18), (15, 22), (16, 22), (23, 22), (24, 22), (31, 22), (42, 18)]:
        if (hx, hy) in front_rocker and not is_boundary(front_rocker, hx, hy):
            px(img, hx, hy, navy[5] if hx < 30 else navy[4])

    return img


def draw_mussel_hod():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    straw = PAL["straw"]
    navy = PAL["navy"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadow under the flat heel
    hline(img, 6, 25, 28, asphalt[1])
    hline(img, 7, 24, 29, asphalt[1])
    hline(img, 9, 22, 29, asphalt[0])
    hline(img, 10, 21, 30, asphalt[1])
    hline(img, 12, 19, 30, asphalt[0])

    # 2. Tall wedge-shaped wicker basket body + flat heel
    basket_mask = set()
    row_spans = {
        5: (8, 23),
        6: (7, 24),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (5, 26),
        15: (5, 26),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (8, 23),
        24: (8, 23),
        25: (8, 23),
        26: (8, 23),
        27: (8, 23),
        28: (8, 23),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            basket_mask.add((x, y))

    for x, y in basket_mask:
        if is_boundary(basket_mask, x, y):
            px(img, x, y, straw[0])
        else:
            # Base directional lighting left -> right
            if x <= 11:
                base_idx = 4
            elif x <= 19:
                base_idx = 3
            else:
                base_idx = 2

            # Woven reed basketry texture on wedge body
            if 13 <= y <= 25:
                stake = (x in (8, 12, 16, 20, 23))
                alt = ((x + (y % 2) * 2) % 4 == 0)
                idx = base_idx
                if stake:
                    idx = max(1, base_idx - 1)
                elif alt:
                    idx = min(5, base_idx + 1)
                if y % 3 == 0:
                    idx = max(1, idx - 1)
                px(img, x, y, straw[idx])
            else:
                px(img, x, y, straw[base_idx])

    # Reinforced flat heel at bottom (y = 26..28, x = 8..23)
    hline(img, 9, 22, 26, straw[1])
    for x in range(9, 23):
        if (x % 3) == 0:
            px(img, x, 27, straw[1])
        else:
            px(img, x, 27, straw[5] if x < 13 else (straw[4] if x < 18 else straw[2]))
    hline(img, 8, 23, 28, straw[0])

    # 3. Blue-black mussels heaped high above the sloping mouth
    mussel_mask = set()
    mussel_spans = {
        2: (12, 19),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (6, 25),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
    }
    for y, (x0, x1) in mussel_spans.items():
        for x in range(x0, x1 + 1):
            mussel_mask.add((x, y))

    for x, y in mussel_mask:
        if is_boundary(mussel_mask, x, y):
            px(img, x, y, navy[0])
        else:
            px(img, x, y, kuro[1] if (x + y) % 2 == 0 else navy[1])

    # Draw distinct overlapping glossy blue-black mussel shells from back to front
    shells = [
        (13, 3), (17, 3),
        (10, 4), (15, 4), (20, 4),
        (8, 6), (12, 6), (17, 6), (22, 6),
        (7, 8), (11, 8), (15, 8), (19, 8), (23, 8),
        (7, 10), (11, 10), (15, 10), (19, 10), (23, 10),
        (10, 12), (14, 12), (18, 12), (21, 11),
    ]
    for cx, cy in shells:
        # 4x3 oval shell cluster
        pts = [
            (cx - 1, cy - 1, navy[4] if cx < 19 else navy[3]),
            (cx, cy - 1, navy[5] if cx < 16 else navy[4]),
            (cx + 1, cy - 1, navy[2]),
            (cx - 1, cy, navy[3] if cx < 19 else navy[2]),
            (cx, cy, navy[2]),
            (cx + 1, cy, navy[1]),
            (cx + 2, cy, navy[0]),
            (cx - 1, cy + 1, navy[1]),
            (cx, cy + 1, kuro[1]),
            (cx + 1, cy + 1, navy[0]),
        ]
        for sx, sy, col in pts:
            if (sx, sy) in mussel_mask and not is_boundary(mussel_mask, sx, sy):
                px(img, sx, sy, col)

    # 4. Sloping braided wicker mouth collar (slopes from high back y=5 down to front y=13..14)
    left_slope = [(7, 5), (6, 6), (6, 7), (5, 8), (5, 9), (4, 10), (4, 11)]
    for lx, ly in left_slope:
        px(img, lx, ly, straw[0])
        px(img, lx + 1, ly, straw[5] if (ly % 2 == 0) else straw[4])
        px(img, lx + 2, ly, straw[1])

    right_slope = [(24, 5), (25, 6), (25, 7), (26, 8), (26, 9), (27, 10), (27, 11)]
    for rx, ry in right_slope:
        px(img, rx, ry, straw[0])
        px(img, rx - 1, ry, straw[3] if (ry % 2 == 0) else straw[2])
        px(img, rx - 2, ry, straw[1])

    # Front lip of the sloping wicker mouth
    for x in range(4, 28):
        if x in (4, 5, 26, 27):
            ry = 11
        elif x in (6, 7, 24, 25):
            ry = 12
        elif x in (8, 9, 22, 23):
            ry = 13
        else:
            ry = 14

        if x in (4, 27):
            px(img, x, ry, straw[0])
            px(img, x, ry + 1, straw[0])
        else:
            px(img, x, ry - 1, straw[0])
            braid_hi = straw[5] if x < 14 else (straw[4] if x < 21 else straw[3])
            braid_lo = straw[3] if x < 14 else (straw[2] if x < 21 else straw[1])
            px(img, x, ry, braid_hi if (x % 2 == 0) else braid_lo)
            px(img, x, ry + 1, straw[2] if x < 16 else straw[1])

    # 5. Two broad leather straps folded against the front
    for strap_idx, x0 in enumerate([9, 19]):
        is_left = (strap_idx == 0)
        # Contact shadow cast onto wicker to the right and bottom of each folded strap
        for sy in range(15, 25):
            if (x0 + 4, sy) in basket_mask and not is_boundary(basket_mask, x0 + 4, sy):
                px(img, x0 + 4, sy, straw[1])
        for sx in range(x0 + 1, x0 + 4):
            px(img, sx, 25, straw[1])

        # Strap outline (wood[0])
        hline(img, x0, x0 + 3, 13, wood[0])
        vline(img, x0, 13, 24, wood[0])
        vline(img, x0 + 3, 13, 24, wood[0])
        hline(img, x0, x0 + 3, 24, wood[0])

        # Upper strap band attaching at rim (y = 14..18)
        px(img, x0 + 1, 14, wood[5] if is_left else wood[4])
        px(img, x0 + 2, 14, wood[4] if is_left else wood[3])
        for sy in (15, 16):
            px(img, x0 + 1, sy, wood[4] if is_left else wood[3])
            px(img, x0 + 2, sy, wood[3] if is_left else wood[2])

        # Metal keeper/buckle glint at y = 17
        px(img, x0 + 1, 17, steel[5] if is_left else steel[4])
        px(img, x0 + 2, 17, steel[3])

        # Deep leather fold crease at y = 18
        px(img, x0 + 1, 18, wood[1])
        px(img, x0 + 2, 18, wood[0])

        # Broad folded-over lower leather loop (y = 19..23)
        px(img, x0 + 1, 19, wood[6] if is_left else wood[5])
        px(img, x0 + 2, 19, wood[5] if is_left else wood[4])
        for sy in (20, 21):
            px(img, x0 + 1, sy, wood[4] if is_left else wood[3])
            px(img, x0 + 2, sy, wood[3] if is_left else wood[2])
        # Tucked strap tip seam at y = 22 and bottom bend at y = 23
        px(img, x0 + 1, 22, wood[2])
        px(img, x0 + 2, 22, wood[1])
        px(img, x0 + 1, 23, wood[3] if is_left else wood[2])
        px(img, x0 + 2, 23, wood[2] if is_left else wood[1])

    return img


def draw_surfboard_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]

    # 1. Soft opaque ground contact shadows under the two trestles & board
    for cx in (15, 32):
        hline(img, cx - 6, cx + 6, 27, asphalt[1])
        hline(img, cx - 7, cx + 7, 28, asphalt[1])
        hline(img, cx - 5, cx + 5, 28, asphalt[0])
        hline(img, cx - 6, cx + 6, 29, asphalt[1])
        hline(img, cx - 4, cx + 4, 29, asphalt[0])
    hline(img, 20, 27, 28, asphalt[1])

    # 2. Two low blue 3D sawhorse trestles (back legs + crossbars + front splayed legs)
    for idx, cx in enumerate((15, 32)):
        is_left_trestle = (idx == 0)

        # Back legs (offset higher to y=25 for 3/4 depth)
        back_mask = set()
        for y in range(15, 26):
            t = (y - 15) / 10.0
            lx = int(round((cx - 2) - 1.5 * t))
            rx = int(round((cx + 2) + 1.5 * t))
            for dx in (-1, 0, 1):
                back_mask.add((lx + dx, y))
                back_mask.add((rx + dx, y))
        # Side depth stretcher bar at y = 20..21
        for x in range(cx - 4, cx + 5):
            back_mask.add((x, 20))
            back_mask.add((x, 21))

        for x, y in back_mask:
            if is_boundary(back_mask, x, y):
                px(img, x, y, blue[0])
            else:
                px(img, x, y, blue[1])

        # Front A-frame legs & front stretcher bar (landing at y = 28)
        front_mask = set()
        # Top bearer saddle right beneath the surfboard
        for x in range(cx - 4, cx + 5):
            for y in range(15, 19):
                front_mask.add((x, y))

        # Splayed front-left and front-right legs
        for y in range(17, 29):
            t = (y - 17) / 11.0
            fl_x = int(round((cx - 2.5) - 2.2 * t))
            fr_x = int(round((cx + 2.5) + 2.2 * t))
            for dx in range(-1, 3):
                front_mask.add((fl_x + dx - 1, y))
                front_mask.add((fr_x + dx - 1, y))

        # Horizontal front stretcher crossbar at y = 23..25
        for x in range(cx - 4, cx + 5):
            for y in range(23, 26):
                front_mask.add((x, y))

        for x, y in front_mask:
            if is_boundary(front_mask, x, y):
                px(img, x, y, blue[0])
            else:
                if y <= 17:
                    # Cast shadow directly under surfboard overhang
                    px(img, x, y, blue[1])
                elif y == 24 and (cx - 3 <= x <= cx + 3):
                    # Lit front crossbar face
                    px(img, x, y, blue[4] if x <= cx else blue[3])
                else:
                    if x < cx:
                        # Front-left leg
                        if (x - 1, y) in front_mask and is_boundary(front_mask, x - 1, y):
                            px(img, x, y, blue[5] if (is_left_trestle and 19 <= y <= 21) else blue[4])
                        else:
                            px(img, x, y, blue[3])
                    else:
                        # Front-right leg
                        if (x + 1, y) in front_mask and is_boundary(front_mask, x + 1, y):
                            px(img, x, y, blue[2])
                        else:
                            px(img, x, y, blue[3] if is_left_trestle else blue[2])

    # 3. Honey-colored surfboard seat (pointed nose on left x=2, deep swallowtail notch on right x=39..45)
    deck_mask = set()
    for x in range(2, 46):
        if x == 2:
            yt, yb = 10, 10
        elif x == 3:
            yt, yb = 9, 11
        elif x == 4:
            yt, yb = 8, 12
        elif x in (5, 6):
            yt, yb = 7, 13
        elif 7 <= x <= 11:
            yt, yb = 6, 14
        elif 12 <= x <= 42:
            yt, yb = 6, 14
        elif x in (43, 44):
            yt, yb = 6, 14
        else:  # x == 45
            yt, yb = 7, 13

        for y in range(yt, yb + 1):
            deck_mask.add((x, y))

    # Carve deep swallowtail V-notch into the right tail (x = 39..45)
    notch_cut = {
        39: range(10, 11),
        40: range(10, 11),
        41: range(9, 12),
        42: range(9, 12),
        43: range(8, 13),
        44: range(8, 13),
        45: range(8, 13),
    }
    for nx, nys in notch_cut.items():
        for ny in nys:
            deck_mask.discard((nx, ny))
    # Taper extreme outer tips of swallowtail horns at x=45
    deck_mask.discard((45, 6))
    deck_mask.discard((45, 14))

    # Extrude 2px downward for 3/4 surfboard rail thickness
    rail_1 = set()
    rail_2 = set()
    for x, y in deck_mask:
        if (x, y + 1) not in deck_mask:
            rail_1.add((x, y + 1))
        if x not in (2, 45):
            if (x, y + 1) not in deck_mask and (x, y + 2) not in deck_mask:
                rail_2.add((x, y + 2))

    full_board = deck_mask | rail_1 | rail_2

    # Render extruded 3D rail thickness & bottom outline first
    for x, y in rail_2:
        px(img, x, y, yellow[0])
    for x, y in rail_1:
        if is_boundary(full_board, x, y):
            px(img, x, y, yellow[0])
        else:
            px(img, x, y, yellow[2] if x < 28 else yellow[1])

    # Render surfboard top deck
    for x, y in deck_mask:
        # Outer perimeter touching air/trestles gets dark wood-honey outline yellow[0]
        if (
            (x - 1, y) not in full_board
            or (x + 1, y) not in full_board
            or (x, y - 1) not in full_board
            or (x, y + 1) not in full_board
        ):
            px(img, x, y, yellow[0])
        elif (x, y + 1) not in deck_mask:
            # Front/lower bevel edge where top deck meets the rounded vertical rail
            if x >= 40 and y <= 9:
                # Upper swallowtail horn inner notch bevel
                px(img, x, y, yellow[2])
            else:
                px(img, x, y, yellow[4] if x < 28 else yellow[3])
        elif y == 10 and 3 <= x <= 38:
            # Classic longitudinal wooden surfboard center stringer
            if x == 38:
                px(img, x, y, yellow[0])
            else:
                px(img, x, y, yellow[2] if x < 22 else yellow[1])
        elif (x, y - 1) in deck_mask and (x, y - 2) not in full_board:
            # Glossy top-left deck rail sheen
            px(img, x, y, yellow[5] if x < 30 else yellow[4])
        else:
            # Warm honey-colored wood deck shading + subtle longitudinal grain
            if y < 10:
                if y == 8 and 10 <= x <= 24:
                    px(img, x, y, yellow[5])
                else:
                    px(img, x, y, yellow[4] if x < 30 else yellow[3])
            else:
                if y == 12 and 9 <= x <= 21:
                    px(img, x, y, yellow[4])
                else:
                    px(img, x, y, yellow[3] if x < 33 else yellow[2])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-wave-runner-cradle", (48, 32), draw_wave_runner_cradle()),
        ("fa-harbor-mussel-hod", (32, 32), draw_mussel_hod()),
        ("fa-harbor-surfboard-bench", (48, 32), draw_surfboard_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()