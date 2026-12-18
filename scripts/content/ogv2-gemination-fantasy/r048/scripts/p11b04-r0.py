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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def outline_from_mask(mask, w, h):
    border = set()
    for (x, y) in mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in mask:
                border.add((x, y))
                break
    return border


def draw_ribbon_topiary():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = RAMP["foliage"]
    lwn = RAMP["lawn"]
    brk = RAMP["brick"]
    sol = RAMP["soil"]
    wod = RAMP["wood"]
    pav = RAMP["pavement"]
    asp = RAMP["asphalt"]

    # 1. Soft opaque contact shadow under the terracotta pot
    hline(img, 9, 23, 27, pav[1])
    hline(img, 10, 22, 27, pav[0])
    hline(img, 8, 24, 28, pav[0])
    hline(img, 10, 22, 28, asp[0])
    hline(img, 9, 23, 29, pav[0])
    hline(img, 11, 21, 29, asp[0])
    hline(img, 11, 21, 30, pav[0])

    # 2. Terracotta pot in 3/4 top-down view
    # Tapered lower clay body (y = 23..29)
    pot_body_spans = {
        23: (9, 22),
        24: (9, 22),
        25: (10, 21),
        26: (10, 21),
        27: (10, 21),
        28: (11, 20),
        29: (12, 19),
    }
    pot_body_mask = set()
    for y, (x1, x2) in pot_body_spans.items():
        for x in range(x1, x2 + 1):
            pot_body_mask.add((x, y))

    for (x, y) in pot_body_mask:
        if y == 24:
            # Cast shadow directly beneath overhanging rolled rim
            c = brk[2] if x <= 14 else brk[1]
        else:
            if x <= 11:
                c = brk[4]
            elif x <= 13:
                c = brk[6] if (x == 12 and 25 <= y <= 26) else brk[5]
            elif x <= 15:
                c = brk[4]
            elif x <= 17:
                c = brk[3]
            elif x <= 19:
                c = brk[2]
            else:
                c = brk[1]
        px(img, x, y, c)

    for (x, y) in outline_from_mask(pot_body_mask, 32, 32):
        if y >= 24:
            px(img, x, y, brk[0])

    # Rolled rim & visible 3/4 top plane (y = 18..23)
    rim_spans = {
        18: (11, 20),
        19: (9, 22),
        20: (8, 23),
        21: (8, 23),
        22: (8, 23),
        23: (9, 22),
    }
    rim_mask = set()
    for y, (x1, x2) in rim_spans.items():
        for x in range(x1, x2 + 1):
            rim_mask.add((x, y))

    for (x, y) in rim_mask:
        if y == 23:
            # Bottom lip of the thick rolled rim
            c = brk[1] if x >= 17 else (brk[2] if x >= 12 else brk[0])
        elif y == 22:
            # Front vertical face of the rolled rim
            if x <= 10:
                c = brk[4]
            elif x <= 13:
                c = brk[6]
            elif x <= 16:
                c = brk[5]
            elif x <= 19:
                c = brk[4]
            elif x <= 21:
                c = brk[3]
            else:
                c = brk[2]
        else:
            # Upper top plane of rim
            if x <= 13:
                c = brk[6]
            elif x <= 17:
                c = brk[5]
            elif x <= 20:
                c = brk[4]
            else:
                c = brk[3]
        px(img, x, y, c)

    for (x, y) in outline_from_mask(rim_mask, 32, 32):
        if y < 23 or x in (9, 22):
            px(img, x, y, brk[0])
    hline(img, 10, 11, 23, brk[1])
    hline(img, 20, 21, 23, brk[0])

    # Potting soil ellipse inside the 3/4 rim (y = 19..21)
    hline(img, 11, 14, 19, sol[0])
    hline(img, 15, 20, 19, sol[1])
    hline(img, 10, 13, 20, sol[1])
    hline(img, 14, 18, 20, sol[2])
    hline(img, 19, 21, 20, sol[1])
    hline(img, 11, 17, 21, sol[2])
    hline(img, 18, 20, 21, sol[1])
    px(img, 12, 20, sol[3])
    px(img, 19, 20, sol[3])
    px(img, 13, 21, sol[3])

    # 3. Short bare wooden trunk emerging from soil center (x = 14..17, y = 13..21)
    px(img, 13, 21, sol[0])
    px(img, 14, 21, wod[2])
    px(img, 15, 21, wod[4])
    px(img, 16, 21, wod[3])
    px(img, 17, 21, wod[1])
    px(img, 18, 21, sol[0])

    for y in range(13, 21):
        px(img, 14, y, wod[0])
        px(img, 17, y, wod[0])
        if y <= 14:
            px(img, 15, y, wod[2])
            px(img, 16, y, wod[1])
        else:
            px(img, 15, y, wod[5] if 17 <= y <= 19 else wod[4])
            px(img, 16, y, wod[3] if y >= 16 else wod[2])

    # 4. Two clipped green boxwood tails pointing down on either side of trunk
    left_tail_rows = {
        12: [(7, 12)],
        13: [(6, 12)],
        14: [(6, 12)],
        15: [(5, 11)],
        16: [(5, 11)],
        17: [(4, 11)],
        18: [(4, 10)],
        19: [(4, 6), (8, 10)],
        20: [(4, 5), (9, 10)],
        21: [(4, 4)],
    }
    right_tail_rows = {
        12: [(19, 24)],
        13: [(19, 25)],
        14: [(19, 25)],
        15: [(20, 26)],
        16: [(20, 26)],
        17: [(20, 27)],
        18: [(21, 27)],
        19: [(21, 23), (25, 27)],
        20: [(21, 22), (26, 27)],
        21: [(27, 27)],
    }

    left_tail_mask = set()
    for y, segs in left_tail_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                left_tail_mask.add((x, y))

    for (x, y) in left_tail_mask:
        if y <= 14:
            c = fol[1] if x >= 9 else fol[2]
        else:
            if x <= 6:
                c = fol[5] if y <= 17 else fol[4]
            elif x <= 8:
                c = fol[4] if y <= 16 else lwn[2]
            else:
                c = fol[3] if y <= 17 else fol[2]
        px(img, x, y, c)
    for (x, y) in outline_from_mask(left_tail_mask, 32, 32):
        px(img, x, y, fol[0])

    right_tail_mask = set()
    for y, segs in right_tail_rows.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                right_tail_mask.add((x, y))

    for (x, y) in right_tail_mask:
        if y <= 14:
            c = fol[1]
        else:
            if x <= 22:
                c = fol[4] if y <= 17 else fol[3]
            elif x <= 24:
                c = lwn[2] if y <= 16 else fol[2]
            else:
                c = fol[2] if y <= 17 else fol[1]
        px(img, x, y, c)
    for (x, y) in outline_from_mask(right_tail_mask, 32, 32):
        px(img, x, y, fol[0])

    # 5. Solid clipped boxwood bow: two rounded loops + central knot, NO holes
    left_loop_spans = {
        1: (4, 8),
        2: (2, 10),
        3: (2, 11),
        4: (1, 12),
        5: (1, 12),
        6: (1, 12),
        7: (1, 12),
        8: (1, 12),
        9: (1, 12),
        10: (1, 12),
        11: (1, 12),
        12: (2, 12),
        13: (2, 10),
        14: (4, 8),
    }
    right_loop_spans = {
        y: (31 - x2, 31 - x1) for y, (x1, x2) in left_loop_spans.items()
    }
    knot_spans = {
        3: (13, 18),
        4: (12, 19),
        5: (12, 19),
        6: (12, 19),
        7: (12, 19),
        8: (12, 19),
        9: (12, 19),
        10: (12, 19),
        11: (12, 19),
        12: (12, 19),
        13: (13, 18),
    }

    bow_mask = set()
    left_mask = set()
    right_mask = set()
    knot_mask = set()

    for y, (x1, x2) in left_loop_spans.items():
        for x in range(x1, x2 + 1):
            left_mask.add((x, y))
            bow_mask.add((x, y))
    for y, (x1, x2) in right_loop_spans.items():
        for x in range(x1, x2 + 1):
            right_mask.add((x, y))
            bow_mask.add((x, y))
    for y, (x1, x2) in knot_spans.items():
        for x in range(x1, x2 + 1):
            knot_mask.add((x, y))
            bow_mask.add((x, y))

    # Solid 3/4 top-down shading across left loop (top plane y=2..7, front y=8..13)
    for (x, y) in left_mask:
        if y <= 5:
            if 3 <= x <= 8 and y <= 4:
                c = fol[6]
            elif x <= 9:
                c = fol[5]
            else:
                c = lwn[4]
        elif y <= 7:
            if x <= 7 and y == 6:
                c = fol[5]
            elif x <= 9:
                c = lwn[4]
            else:
                c = fol[4]
        elif y <= 9:
            c = fol[4] if x <= 7 else lwn[2]
        elif y <= 11:
            c = fol[3] if x <= 8 else fol[2]
        else:
            c = fol[2] if (y == 12 and x <= 6) else fol[1]
        px(img, x, y, c)

    # Solid 3/4 top-down shading across right loop (slightly deeper shade on right)
    for (x, y) in right_mask:
        if y <= 5:
            if 22 <= x <= 26 and y <= 3:
                c = fol[6]
            elif x <= 27:
                c = fol[5]
            else:
                c = fol[4]
        elif y <= 7:
            if x <= 25 and y == 6:
                c = lwn[4]
            elif x <= 27:
                c = fol[4]
            else:
                c = lwn[2]
        elif y <= 9:
            c = lwn[2] if x <= 25 else fol[3]
        elif y <= 11:
            c = fol[2]
        else:
            c = fol[1]
        px(img, x, y, c)

    # Leafy boxwood tufts across solid domes (convex texture, zero holes/dark spots)
    leaf_accents = [
        (3, 5, fol[6]), (6, 5, fol[6]), (8, 3, fol[6]),
        (4, 7, fol[5]), (7, 7, fol[5]), (2, 7, fol[5]),
        (3, 9, fol[4]), (6, 10, fol[4]), (8, 8, fol[4]),
        (5, 12, fol[2]), (8, 11, fol[3]),
        (21, 4, fol[6]), (24, 4, fol[6]),
        (22, 6, fol[5]), (25, 5, fol[5]), (27, 4, fol[5]),
        (23, 8, fol[4]), (26, 7, fol[4]), (21, 8, fol[4]),
        (24, 10, fol[3]), (27, 9, fol[3]), (22, 11, fol[3]),
    ]
    for ax, ay, ac in leaf_accents:
        px(img, ax, ay, ac)

    # Central plump bow knot sitting proud between the two loops
    for (x, y) in knot_mask:
        if y <= 5:
            c = fol[6] if (14 <= x <= 16) else fol[5]
        elif y <= 7:
            c = fol[5] if (y == 6 and x <= 16) else lwn[4]
        elif y <= 9:
            c = fol[4] if x <= 16 else lwn[2]
        elif y <= 11:
            c = fol[3] if x <= 16 else fol[2]
        else:
            c = fol[1]
        px(img, x, y, c)

    px(img, 14, 6, fol[6])
    px(img, 15, 8, fol[4])
    px(img, 17, 7, fol[4])

    # Crisp vertical knot-wrap seams & tiny edge gather notches right at the seam
    for y in range(4, 13):
        seam_col = fol[0] if y in (4, 11, 12) else fol[1]
        px(img, 12, y, seam_col)
        px(img, 19, y, seam_col)
    # Short 2px horizontal gather creases attached directly to the knot seam
    hline(img, 10, 11, 7, fol[2])
    hline(img, 10, 11, 9, fol[2])
    hline(img, 20, 21, 7, fol[2])
    hline(img, 20, 21, 9, fol[1])

    # Material-matched dark foliage outline around the solid bow silhouette
    for (x, y) in outline_from_mask(bow_mask, 32, 32):
        px(img, x, y, fol[0])
    # Reinforce rounded bottom cap of central knot over the trunk
    hline(img, 13, 18, 13, fol[0])
    draw.point([(13, 3), (18, 3)], fill=fol[0])

    return img


def draw_parsnip_bundle():
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    crm = RAMP["cream"]
    mos = RAMP["moss"]
    fol = RAMP["foliage"]
    grn = RAMP["green"]
    stw = RAMP["straw"]
    pav = RAMP["pavement"]
    asp = RAMP["asphalt"]

    # 1. Grounded contact shadow beneath the horizontal bundle (opaque pixels only)
    hline(img, 25, 28, 13, pav[0])
    hline(img, 3, 26, 14, pav[0])
    hline(img, 6, 23, 14, asp[0])
    hline(img, 5, 22, 15, pav[0])
    hline(img, 8, 19, 15, asp[0])

    # 2. Lush ruffled leafy green parsnip tops on the left (x = 1..9, y = 1..13)
    leaf_spans = {
        1: (4, 7),
        2: (2, 8),
        3: (2, 9),
        4: (3, 9),
        5: (1, 9),
        6: (1, 9),
        7: (1, 9),
        8: (2, 9),
        9: (3, 9),
        10: (2, 9),
        11: (2, 9),
        12: (3, 9),
        13: (4, 7),
    }
    leaf_mask = set()
    for y, (x1, x2) in leaf_spans.items():
        for x in range(x1, x2 + 1):
            leaf_mask.add((x, y))

    for (x, y) in leaf_mask:
        if y <= 4:
            if y == 2 and 4 <= x <= 6:
                c = fol[6]
            elif y <= 3 and x <= 7:
                c = fol[5]
            else:
                c = fol[4]
        elif y <= 8:
            if y == 5 and 2 <= x <= 4:
                c = fol[6]
            elif y <= 6 and x <= 6:
                c = fol[5]
            elif y <= 7 and x <= 5:
                c = grn[3]
            elif y == 7:
                c = fol[3]
            else:
                c = fol[2]
        else:
            if y == 10 and 3 <= x <= 5:
                c = fol[4]
            elif y <= 10:
                c = fol[3]
            elif y == 11:
                c = fol[2]
            else:
                c = fol[1]
        px(img, x, y, c)

    # Stem gather grooves converging into the twine wrap at x = 7..8
    px(img, 7, 4, fol[2])
    px(img, 8, 4, fol[1])
    px(img, 7, 7, fol[1])
    px(img, 8, 7, fol[1])
    px(img, 7, 10, fol[1])
    px(img, 8, 10, fol[1])
    vline(img, 8, 3, 12, fol[1])
    px(img, 8, 5, fol[3])
    px(img, 8, 8, fol[3])

    for (x, y) in outline_from_mask(leaf_mask, 32, 16):
        if x < 9:
            px(img, x, y, fol[0])

    # 3. Four cream parsnips lying side by side in 3/4 top-down depth,
    #    broad crowns on the left (x = 10..15) tapering to 4 staggered root tips on the right
    # Parsnip 1 (back-top, y = 1..4, tip at x = 27)
    hline(img, 12, 22, 1, crm[0])
    px(img, 11, 2, crm[0])
    px(img, 12, 2, mos[4])
    hline(img, 13, 18, 2, crm[6])
    hline(img, 19, 22, 2, crm[5])
    hline(img, 23, 25, 2, crm[0])
    px(img, 11, 3, crm[0])
    px(img, 12, 3, mos[3])
    hline(img, 13, 19, 3, crm[4])
    px(img, 16, 3, crm[3])
    hline(img, 20, 23, 3, crm[3])
    hline(img, 24, 25, 3, crm[4])
    hline(img, 26, 27, 3, crm[0])
    hline(img, 12, 26, 4, crm[0])

    # Parsnip 2 (upper-middle, y = 4..7, tip at x = 29)
    hline(img, 11, 12, 4, crm[0])
    hline(img, 13, 21, 4, crm[1])
    hline(img, 22, 25, 4, crm[0])
    px(img, 10, 5, crm[0])
    px(img, 11, 5, mos[4])
    px(img, 12, 5, mos[5])
    hline(img, 13, 19, 5, crm[6])
    hline(img, 20, 24, 5, crm[5])
    px(img, 25, 5, crm[4])
    hline(img, 26, 27, 5, crm[0])
    px(img, 10, 6, crm[0])
    px(img, 11, 6, mos[3])
    hline(img, 12, 14, 6, crm[5])
    hline(img, 15, 22, 6, crm[4])
    hline(img, 18, 19, 6, crm[2])
    hline(img, 23, 26, 6, crm[3])
    px(img, 27, 6, crm[4])
    hline(img, 28, 29, 6, crm[0])
    hline(img, 11, 28, 7, crm[0])

    # Parsnip 3 (lower-middle, y = 7..10, tip at x = 30)
    hline(img, 11, 12, 7, crm[0])
    hline(img, 13, 22, 7, crm[1])
    hline(img, 23, 26, 7, crm[0])
    px(img, 10, 8, crm[0])
    px(img, 11, 8, mos[3])
    px(img, 12, 8, mos[4])
    hline(img, 13, 20, 8, crm[6])
    hline(img, 21, 25, 8, crm[5])
    px(img, 26, 8, crm[4])
    hline(img, 27, 28, 8, crm[0])
    px(img, 10, 9, crm[0])
    px(img, 11, 9, mos[2])
    hline(img, 12, 13, 9, crm[5])
    hline(img, 14, 22, 9, crm[4])
    hline(img, 15, 16, 9, crm[3])
    px(img, 21, 9, crm[2])
    hline(img, 23, 27, 9, crm[3])
    px(img, 28, 9, crm[4])
    hline(img, 29, 30, 9, crm[0])
    hline(img, 11, 29, 10, crm[0])

    # Parsnip 4 (front-most full 3/4 root, y = 10..14, tip at x = 28)
    hline(img, 12, 13, 10, crm[0])
    hline(img, 14, 21, 10, crm[1])
    hline(img, 22, 24, 10, crm[0])
    px(img, 11, 11, crm[0])
    px(img, 12, 11, mos[3])
    hline(img, 13, 19, 11, crm[6])
    hline(img, 20, 23, 11, crm[5])
    px(img, 24, 11, crm[4])
    hline(img, 25, 26, 11, crm[0])
    px(img, 11, 12, crm[0])
    px(img, 12, 12, mos[2])
    hline(img, 13, 19, 12, crm[4])
    hline(img, 17, 18, 12, crm[2])
    hline(img, 20, 24, 12, crm[3])
    hline(img, 25, 26, 12, crm[2])
    hline(img, 27, 28, 12, crm[0])
    hline(img, 11, 12, 13, crm[0])
    hline(img, 13, 19, 13, crm[2])
    hline(img, 20, 23, 13, crm[1])
    hline(img, 24, 27, 13, crm[0])
    hline(img, 13, 23, 14, crm[0])

    # 4. Rustic twine wrap & knot binding the gathered leafy tops (x = 9..11, y = 2..13)
    hline(img, 9, 10, 2, stw[0])
    px(img, 9, 3, stw[4])
    px(img, 10, 3, stw[5])
    px(img, 9, 4, stw[3])
    px(img, 10, 4, stw[4])
    px(img, 9, 5, stw[3])
    px(img, 10, 5, stw[5])
    px(img, 11, 5, stw[0])
    px(img, 9, 6, stw[2])
    px(img, 10, 6, stw[4])
    px(img, 11, 6, stw[5])
    px(img, 9, 7, stw[2])
    px(img, 10, 7, stw[1])
    px(img, 11, 7, stw[3])
    px(img, 9, 8, stw[3])
    px(img, 10, 8, stw[2])
    px(img, 11, 8, stw[4])
    px(img, 9, 9, stw[2])
    px(img, 10, 9, stw[3])
    px(img, 11, 9, stw[0])
    px(img, 9, 10, stw[2])
    px(img, 10, 10, stw[1])
    px(img, 9, 11, stw[1])
    px(img, 10, 11, stw[2])
    px(img, 9, 12, stw[1])
    px(img, 10, 12, stw[1])
    draw.line([(9, 13), (10, 13)], fill=stw[0])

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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-ribbon-topiary", (32, 32), draw_ribbon_topiary()),
        ("fa-garden-parsnip-bundle", (32, 16), draw_parsnip_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()