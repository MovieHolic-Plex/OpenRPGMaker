import os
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


def hex_to_rgba(hex_code):
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect_fill(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def is_border_cell(x, y, mask):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_ship_biscuit_press():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    darkwood = RAMPS["darkwood"]
    steel = RAMPS["steel"]
    cream = RAMPS["cream"]

    # Soft opaque contact shadow under the oak base
    hline(img, 5, 26, 30, darkwood[0])
    hline(img, 4, 27, 29, darkwood[0])
    px(img, 3, 29, wood[0])
    px(img, 28, 29, wood[0])

    # Top handle on the raised lid
    hline(img, 13, 18, 1, wood[0])
    px(img, 12, 2, steel[0])
    px(img, 19, 2, steel[0])
    px(img, 13, 2, cedar[5])
    hline(img, 14, 16, 2, wood[6])
    hline(img, 17, 18, 2, wood[5])
    px(img, 12, 3, steel[3])
    px(img, 13, 3, steel[4])
    px(img, 18, 3, steel[2])
    px(img, 19, 3, steel[1])

    # Raised hinged oak lid: x=4..27, y=3..15
    hline(img, 5, 11, 3, wood[0])
    hline(img, 14, 17, 3, wood[0])
    hline(img, 20, 26, 3, wood[0])

    # 3/4 top thickness plane of the raised oak lid
    vline(img, 4, 4, 14, wood[0])
    vline(img, 27, 4, 14, wood[0])
    hline(img, 5, 11, 4, cedar[5])
    hline(img, 12, 19, 4, wood[6])
    hline(img, 20, 26, 4, wood[5])
    px(img, 9, 4, wood[5])
    px(img, 23, 4, wood[4])

    # Upper oak frame rail of raised lid
    hline(img, 5, 15, 5, wood[5])
    hline(img, 16, 24, 5, wood[4])
    hline(img, 25, 26, 5, wood[3])
    px(img, 6, 5, wood[6])

    # Left and right stiles of raised lid
    for y in range(6, 15):
        px(img, 5, y, wood[5] if y < 11 else wood[4])
        px(img, 6, y, wood[4] if y < 12 else wood[3])
        px(img, 25, y, wood[3])
        px(img, 26, y, wood[2])

    # Recessed underside cavity beneath the raised lid: x=7..24, y=6..13
    rect_fill(img, 7, 6, 24, 13, wood[2])
    hline(img, 7, 24, 6, wood[1])
    vline(img, 7, 6, 13, wood[1])
    hline(img, 8, 24, 10, wood[1])
    vline(img, 15, 7, 13, wood[1])
    vline(img, 16, 7, 13, wood[3])

    # Blunt pegs projecting from beneath the raised lid (2 rows x 4 stout pegs)
    peg_cols = [8, 12, 18, 22]
    peg_rows = [7, 11]
    for py in peg_rows:
        for px_col in peg_cols:
            px(img, px_col + 2, py + 1, wood[0])
            px(img, px_col + 2, py + 2, wood[0])
            px(img, px_col, py + 3, wood[0])
            px(img, px_col + 1, py + 3, wood[0])
            px(img, px_col, py, cedar[5])
            px(img, px_col + 1, py, wood[6])
            px(img, px_col, py + 1, wood[6])
            px(img, px_col + 1, py + 1, wood[4])
            px(img, px_col, py + 2, cedar[4])
            px(img, px_col + 1, py + 2, wood[3])

    # Bottom hinge rail of raised lid
    hline(img, 6, 15, 14, wood[4])
    hline(img, 16, 25, 14, wood[3])
    hline(img, 4, 27, 15, wood[1])

    # Lower oak tray in 3/4 top-down perspective: x=3..28, y=15..29
    vline(img, 3, 16, 28, wood[0])
    vline(img, 28, 16, 28, wood[0])
    hline(img, 4, 27, 15, wood[0])

    # Left and right top rim planes of lower tray
    for y in range(16, 25):
        px(img, 4, y, cedar[5] if y < 20 else wood[6])
        px(img, 5, y, wood[5])
        px(img, 26, y, wood[4])
        px(img, 27, y, wood[3])

    # Two steel book-hinges joining lid and lower tray
    for hx in (8, 21):
        rect_fill(img, hx, 14, hx + 2, 16, steel[2])
        vline(img, hx, 14, 16, steel[0])
        px(img, hx + 1, 14, steel[4])
        px(img, hx + 2, 14, steel[3])
        px(img, hx + 1, 15, steel[5])
        px(img, hx + 2, 15, steel[4])
        px(img, hx + 1, 16, steel[3])
        px(img, hx + 2, 16, steel[1])

    # Lower tray interior mold bed: x=6..25, y=16..24
    rect_fill(img, 6, 16, 25, 24, wood[1])
    vline(img, 15, 16, 24, wood[3])
    vline(img, 16, 16, 24, wood[2])
    hline(img, 6, 25, 20, wood[3])
    hline(img, 16, 25, 20, wood[2])

    # Four pale square biscuits in a 2x2 grid inside the lower tray
    biscuit_boxes = [
        (7, 16),
        (18, 16),
        (7, 21),
        (18, 21),
    ]
    for bx, by in biscuit_boxes:
        rect_fill(img, bx, by, bx + 6, by + 2, cream[5])
        hline(img, bx, bx + 4, by, cream[6])
        px(img, bx, by + 1, cream[6])
        vline(img, bx + 6, by, by + 2, cream[4])
        hline(img, bx + 1, bx + 5, by + 2, cream[4])
        px(img, bx + 2, by + 1, cream[2])
        px(img, bx + 4, by + 1, cream[2])
        hline(img, bx, bx + 2, by + 3, cream[3])
        hline(img, bx + 3, bx + 5, by + 3, cream[2])
        px(img, bx + 6, by + 3, cream[1])

    # Front top bevel of lower oak tray
    hline(img, 4, 12, 25, cedar[5])
    hline(img, 13, 20, 25, wood[6])
    hline(img, 21, 27, 25, wood[5])

    # Front vertical face of lower oak tray showing wood grain and depth: y=26..29
    hline(img, 4, 13, 26, wood[5])
    hline(img, 14, 21, 26, wood[4])
    hline(img, 22, 27, 26, wood[3])

    hline(img, 4, 11, 27, wood[4])
    hline(img, 12, 21, 27, wood[3])
    hline(img, 22, 27, 27, wood[2])
    px(img, 7, 27, wood[5])
    px(img, 19, 27, wood[4])

    hline(img, 4, 14, 28, wood[3])
    hline(img, 15, 23, 28, wood[2])
    hline(img, 24, 27, 28, wood[1])
    px(img, 9, 28, wood[2])

    hline(img, 4, 27, 29, wood[0])

    # Front steel clasp on lower tray
    rect_fill(img, 14, 25, 17, 28, steel[0])
    px(img, 15, 25, steel[5])
    px(img, 16, 25, steel[4])
    px(img, 15, 26, steel[4])
    px(img, 16, 26, steel[3])
    px(img, 15, 27, steel[3])
    px(img, 16, 27, steel[2])

    return img


def draw_reef_coral_fan():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = RAMPS["kuro"]
    red = RAMPS["red"]
    maple = RAMPS["maple"]
    glass = RAMPS["glass"]
    teal = RAMPS["teal"]

    # Opaque water-line contact shadow beneath the low black reef stone
    hline(img, 8, 23, 30, glass[0])
    hline(img, 6, 25, 29, teal[0])
    hline(img, 5, 26, 28, glass[1])
    px(img, 6, 28, glass[3])
    px(img, 7, 28, glass[4])
    px(img, 24, 28, glass[2])

    # Low black reef stone in 3/4 top-down view (y=20..28, x=5..26)
    stone_spans = {
        20: (9, 22),
        21: (7, 24),
        22: (6, 25),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
    }
    stone_mask = set()
    for y, (x0, x1) in stone_spans.items():
        for x in range(x0, x1 + 1):
            stone_mask.add((x, y))

    for (x, y) in stone_mask:
        is_edge = is_border_cell(x, y, stone_mask)
        if is_edge and y >= 24:
            px(img, x, y, kuro[0])
        elif is_edge and y < 24:
            px(img, x, y, kuro[1] if x > 18 else kuro[2])
        elif y <= 23:
            if x < 12:
                col = kuro[5] if (x + y) % 3 != 0 else kuro[4]
            elif x < 19:
                col = kuro[4]
            else:
                col = kuro[3]
            px(img, x, y, col)
        elif y == 24:
            px(img, x, y, kuro[4] if x < 14 else kuro[3])
        else:
            if x < 11:
                col = kuro[2] if y < 27 else kuro[1]
            elif x < 19:
                col = kuro[2] if (x + y) % 2 == 0 and y == 25 else kuro[1]
            else:
                col = kuro[1]
            px(img, x, y, col)

    # Wet basalt highlights and pores on the reef stone
    px(img, 9, 21, kuro[6])
    px(img, 10, 21, kuro[5])
    px(img, 8, 22, kuro[5])
    px(img, 11, 23, kuro[2])
    px(img, 20, 22, kuro[2])
    px(img, 22, 23, kuro[4])
    px(img, 14, 26, kuro[2])
    px(img, 9, 26, kuro[3])

    # Five thick crimson sea-fan forks with clear unobstructed gaps between them
    fork_1 = {
        8: (2, 4),
        9: (1, 5),
        10: (1, 5),
        11: (2, 6),
        12: (3, 7),
        13: (4, 7),
        14: (5, 8),
    }
    fork_2 = {
        4: (7, 10),
        5: (6, 10),
        6: (6, 10),
        7: (7, 11),
        8: (7, 11),
        9: (8, 11),
        10: (8, 11),
        11: (9, 12),
        12: (9, 12),
        13: (9, 12),
        14: (10, 12),
    }
    fork_3 = {
        2: (14, 17),
        3: (13, 18),
        4: (13, 18),
        5: (13, 18),
        6: (13, 18),
        7: (14, 17),
        8: (14, 17),
        9: (14, 17),
        10: (14, 17),
        11: (14, 17),
        12: (14, 17),
        13: (14, 17),
        14: (14, 17),
    }
    fork_4 = {y: (31 - x1, 31 - x0) for y, (x0, x1) in fork_2.items()}
    fork_5 = {y: (31 - x1, 31 - x0) for y, (x0, x1) in fork_1.items()}

    palm_trunk = {
        15: (6, 25),
        16: (8, 23),
        17: (10, 21),
        18: (12, 19),
        19: (13, 18),
        20: (13, 18),
        21: (12, 19),
        22: (11, 20),
    }

    coral_cells = {}
    for f_idx, f_dict in ((0, fork_1), (1, fork_2), (2, fork_3), (3, fork_4), (4, fork_5)):
        for y, (x0, x1) in f_dict.items():
            mid = 0.5 * (x0 + x1)
            for x in range(x0, x1 + 1):
                coral_cells[(x, y)] = (f_idx, x - mid, x0, x1)

    for y, (x0, x1) in palm_trunk.items():
        mid = 0.5 * (x0 + x1)
        for x in range(x0, x1 + 1):
            coral_cells[(x, y)] = (5, x - mid, x0, x1)

    coral_mask = set(coral_cells.keys())

    for (x, y), (part_id, dx_local, x0, x1) in coral_cells.items():
        up_out = (x, y - 1) not in coral_mask
        down_out = (x, y + 1) not in coral_mask
        left_out = (x - 1, y) not in coral_mask
        right_out = (x + 1, y) not in coral_mask

        if up_out or down_out or left_out or right_out:
            if (up_out or left_out) and not (down_out or right_out) and y < 21:
                px(img, x, y, red[0])
            else:
                px(img, x, y, maple[0])
        else:
            # 3/4 top rim crest on the upper rows of each thick fork and upper palm crotches
            is_top_crest = ((x, y - 2) not in coral_mask) and y <= 16
            if is_top_crest:
                if dx_local <= 0.5:
                    px(img, x, y, red[5] if dx_local <= 0.0 and y <= 10 else red[4])
                else:
                    px(img, x, y, red[3])
            elif part_id < 5:
                # Thick fork interior volume with left highlight, central vein pores, and right shade
                if x == x0 + 1 and (x1 - x0) >= 3:
                    col = red[4] if y <= 12 else red[3]
                elif dx_local <= 0.3:
                    col = red[3] if (x + y) % 3 != 0 else red[2]
                else:
                    col = maple[3] if (x + y) % 2 == 0 else maple[2]
                px(img, x, y, col)
            else:
                # Broad cupped palm (y=15..18) and thick holdfast trunk gripping the black stone (y=19..22)
                if 16 <= y <= 17 and 13 <= x <= 18:
                    col = maple[2] if y == 16 else red[2]
                elif y >= 19:
                    if x <= 14:
                        col = red[4] if y == 19 else red[3]
                    elif x <= 16:
                        col = red[3] if (x + y) % 2 == 0 else red[2]
                    else:
                        col = maple[2] if x == 17 else maple[1]
                else:
                    if dx_local < -2.0:
                        col = red[4]
                    elif dx_local <= 1.0:
                        col = red[3] if (x + y) % 3 != 0 else red[2]
                    else:
                        col = maple[3] if dx_local < 4.0 else maple[2]
                px(img, x, y, col)

    return img


def draw_single_turquoise_hull(img, y0):
    teal = RAMPS["teal"]
    wood = RAMPS["wood"]

    profile = {
        0: (2, 7, 11, True),
        1: (2, 7, 11, True),
        2: (2, 7, 11, True),
        3: (2, 7, 11, True),
        4: (2, 7, 11, True),
        5: (2, 7, 11, True),
        6: (2, 7, 11, True),
        7: (2, 7, 11, True),
        8: (2, 7, 11, True),
        9: (2, 7, 11, True),
        10: (2, 7, 11, True),
        11: (2, 6, 10, True),
        12: (2, 6, 10, True),
        13: (2, 5, 9, True),
        14: (2, 5, 9, True),
        15: (2, 4, 8, False),
        16: (1, 4, 8, False),
        17: (1, 3, 7, False),
        18: (1, 3, 6, False),
        19: (1, 2, 5, False),
        20: (1, 2, 3, False),
        21: (1, 1, 2, False),
    }

    rib_xs = {11, 22, 25, 36}

    for d in range(21, -1, -1):
        far_r, near_r, keel_r, has_cavity = profile[d]
        for x in (23 - d, 24 + d):
            fy = y0 + far_r
            ny = y0 + near_r
            ky = y0 + keel_r
            is_right_end = x > 34
            is_left_end = x < 13

            if d == 21:
                px(img, x, fy, teal[4] if is_left_end else teal[3])
                px(img, x, ky, teal[0])
                continue

            if d == 20:
                px(img, x, fy, teal[0])
                px(img, x, ny, teal[5] if is_left_end else teal[4])
                px(img, x, ky, teal[0])
                continue

            px(img, x, fy, teal[0])

            if has_cavity:
                px(img, x, fy + 1, teal[5] if x < 28 else teal[4])
                for cy in range(fy + 2, ny):
                    if x in rib_xs:
                        px(img, x, cy, wood[2] if cy == fy + 2 else wood[3])
                    else:
                        px(img, x, cy, teal[1] if cy == fy + 2 else teal[2])
                px(img, x, ny, teal[5] if x < 31 else teal[4])
            else:
                for dy in range(fy + 1, ny + 1):
                    if is_left_end:
                        px(img, x, dy, teal[5] if dy == fy + 1 else teal[4])
                    else:
                        px(img, x, dy, teal[4] if dy == fy + 1 else teal[3])

            span = max(1, ky - (ny + 1))
            idx = 0
            for hy in range(ny + 1, ky):
                frac = idx / span
                if frac < 0.34:
                    col = teal[4] if (is_left_end and x % 2 == 0) else (teal[2] if is_right_end else teal[3])
                elif frac < 0.68:
                    col = teal[3] if is_left_end else (teal[1] if is_right_end else teal[2])
                else:
                    col = teal[2] if is_left_end else teal[1]
                px(img, x, hy, col)
                idx += 1

            px(img, x, ky, teal[0])

    px(img, 1, y0 + 1, teal[0])
    px(img, 46, y0 + 1, teal[0])


def draw_double_hull_canoe():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    teal = RAMPS["teal"]
    cream = RAMPS["cream"]
    straw = RAMPS["straw"]
    earth = RAMPS["earth"]
    soil = RAMPS["soil"]
    cha = RAMPS["cha"]

    # Sculpted beach sand bed and keel contact shadows tucked under midships
    sand_rows = {
        11: (10, 37),
        12: (7, 40),
        13: (6, 41),
        14: (6, 41),
        15: (7, 40),
        16: (8, 39),
        17: (9, 38),
        25: (9, 38),
        26: (7, 40),
        27: (5, 42),
        28: (5, 42),
        29: (7, 40),
        30: (10, 37),
    }
    sand_mask = set()
    for sy, (sx0, sx1) in sand_rows.items():
        for sx in range(sx0, sx1 + 1):
            sand_mask.add((sx, sy))

    for (sx, sy) in sand_mask:
        is_border = is_border_cell(sx, sy, sand_mask)
        if sy in (13, 28) and 7 <= sx <= 40:
            px(img, sx, sy, soil[0] if 9 <= sx <= 38 else soil[1])
        elif sy == 30 or (is_border and sy >= 28):
            px(img, sx, sy, soil[1] if sx > 24 else soil[2])
        elif is_border:
            px(img, sx, sy, earth[2] if sx < 24 else soil[2])
        else:
            if sy in (14, 29):
                col = straw[3] if (sx + sy) % 3 != 0 else earth[3]
            elif sx < 22:
                col = cream[4] if (sx + sy) % 4 != 0 else straw[4]
            else:
                col = straw[4] if (sx + sy) % 3 != 0 else cream[3]
            px(img, sx, sy, col)

    # Cast shadows of the two crossbenches across the sand gap between hulls
    for bx in (14, 28):
        rect_fill(img, bx + 1, 13, bx + 6, 17, soil[1])
        vline(img, bx + 6, 13, 17, soil[0])

    # Two equal turquoise canoe hulls resting side by side
    draw_single_turquoise_hull(img, y0=1)
    draw_single_turquoise_hull(img, y0=16)

    # Two pale wooden crossbenches joining the hulls
    for bx in (14, 28):
        for sy in (5, 6, 7, 20, 21, 22):
            px(img, bx + 6, sy, teal[0])

        hline(img, bx, bx + 5, 3, cream[0])
        vline(img, bx, 3, 24, cream[0])
        vline(img, bx + 5, 3, 24, cream[0])
        hline(img, bx, bx + 5, 25, cream[0])

        for by in range(4, 24):
            px(img, bx + 1, by, cream[6] if by < 19 else cream[5])
            px(img, bx + 2, by, cream[5])
            px(img, bx + 3, by, cream[4] if by % 4 == 0 else cream[5])
            px(img, bx + 4, by, cream[4] if by < 16 else cream[3])

        px(img, bx + 1, 24, cream[3])
        px(img, bx + 2, 24, cream[3])
        px(img, bx + 3, 24, cream[2])
        px(img, bx + 4, 24, cream[1])
        hline(img, bx + 1, bx + 5, 26, teal[1])

        for ly in (4, 8, 19, 23):
            px(img, bx + 1, ly, cha[4])
            px(img, bx + 4, ly, cha[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ship-biscuit-press", (32, 32), draw_ship_biscuit_press()),
        ("fa-reef-coral-fan", (32, 32), draw_reef_coral_fan()),
        ("fa-double-hull-canoe", (48, 32), draw_double_hull_canoe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()