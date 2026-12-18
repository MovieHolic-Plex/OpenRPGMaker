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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and color is not None:
        img.putpixel((x, y), color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def hline(draw, x0, x1, y, color):
    draw.rectangle([x0, y, x1, y], fill=color)


def vline(draw, x, y0, y1, color):
    draw.rectangle([x, y0, x, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_carrot_cone(img, x0, top_y, right_bias, basket_mask):
    FOL = PAL["foliage"]
    STR = PAL["straw"]
    ORA = PAL["orange"]
    CED = PAL["cedar"]

    # Converging green stem neck right above the tie
    stem_row = [None, FOL[0], FOL[5], FOL[4], FOL[3], FOL[2], FOL[0], None]
    if right_bias:
        stem_row = [None, FOL[0], FOL[4], FOL[3], FOL[2], FOL[1], FOL[0], None]
    for dx, col in enumerate(stem_row):
        px(img, x0 + dx, top_y, col)

    # Snug 2px straw/twine tie resting over the willow rim
    tie_rows = [
        [None, STR[0], STR[5], STR[4], STR[4], STR[3], STR[0], None],
        [None, STR[0], STR[4], STR[3], STR[5], STR[2], STR[0], None],
    ]
    if right_bias:
        tie_rows = [
            [None, STR[0], STR[4], STR[4], STR[3], STR[2], STR[0], None],
            [None, STR[0], STR[3], STR[2], STR[4], STR[1], STR[0], None],
        ]
    for ry, row in enumerate(tie_rows):
        for dx, col in enumerate(row):
            px(img, x0 + dx, top_y + 1 + ry, col)

    # Three tightly bundled chunky carrots forming a downward cone
    O0, O1, O2, O3, O4, O5 = ORA
    if right_bias:
        c_hi, c_lt, c_md, c_dk, c_sh = O4, O4, O3, O2, O1
    else:
        c_hi, c_lt, c_md, c_dk, c_sh = O5, O4, O3, O2, O1

    cone_rows = [
        [O0, c_lt, c_hi, c_lt, c_dk, c_md, c_sh, O0],
        [O0, c_hi, c_lt, c_sh, c_hi, c_md, c_dk, O0],
        [O0, c_lt, c_md, c_dk, c_lt, c_md, c_sh, O0],
        [O0, c_lt, c_dk, c_lt, c_md, c_dk, c_sh, O0],
        [O0, c_md, c_dk, c_lt, c_dk, c_sh, O0, None],
        [None, O0, c_md, c_lt, c_md, c_dk, O0, None],
        [None, O0, c_dk, c_lt, c_md, c_sh, O0, None],
        [None, O0, O0, c_lt, c_md, c_dk, O0, None],
        [None, None, O0, c_lt, c_dk, c_sh, O0, None],
        [None, None, O0, c_md, c_dk, O0, None, None],
        [None, None, O0, c_md, c_sh, O0, None, None],
        [None, None, None, O0, c_md, O0, None, None],
        [None, None, None, O0, c_dk, O0, None, None],
        [None, None, None, None, O0, None, None, None],
    ]

    for ry, row in enumerate(cone_rows):
        y = top_y + 3 + ry
        rightmost_dx = -1
        for dx, col in enumerate(row):
            if col is not None:
                px(img, x0 + dx, y, col)
                rightmost_dx = dx
        # 1px cast shadow onto the woven willow basket immediately to the right
        sx = x0 + rightmost_dx + 1
        if (sx, y) in basket_mask:
            px(img, sx, y, CED[1] if y < 23 else CED[0])


def build_carrot_cones():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    INK = PAL["ink"]
    PAV = PAL["pavement"]
    CED = PAL["cedar"]
    FOL = PAL["foliage"]

    # Soft opaque contact shadow beneath basket base and leaning carrot tips
    hline(draw, 5, 26, 27, PAV[0])
    hline(draw, 6, 25, 28, PAV[0])
    hline(draw, 6, 25, 27, INK[0])
    rect(draw, 6, 28, 9, 29, PAV[0])
    px(img, 7, 28, INK[0])
    px(img, 8, 28, INK[0])
    rect(draw, 14, 29, 17, 30, PAV[0])
    px(img, 15, 29, INK[0])
    px(img, 16, 29, INK[0])
    rect(draw, 22, 28, 25, 29, PAV[0])
    px(img, 23, 28, INK[0])
    px(img, 24, 28, INK[0])

    # Back/side upper rim & dark interior of the low willow basket (3/4 top opening)
    back_spans = {
        7: (6, 25),
        8: (4, 27),
        9: (3, 28),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
    }
    for y, (lx, rx) in back_spans.items():
        hline(draw, lx, rx, y, CED[0])
        if rx - lx >= 4:
            for x in range(lx + 1, rx):
                if x <= lx + 2:
                    col = CED[5] if (x + y) % 2 == 0 else CED[4]
                elif x >= rx - 2:
                    col = CED[3] if (x + y) % 2 == 0 else CED[2]
                else:
                    col = CED[1]
                px(img, x, y, col)

    # Single broad crown of feathery green carrot tops filling the basket top plane
    crown_spans = {
        1: [(10, 14), (16, 20)],
        2: [(7, 24)],
        3: [(5, 26)],
        4: [(4, 27)],
        5: [(4, 27)],
        6: [(3, 28)],
        7: [(3, 28)],
        8: [(4, 28)],
        9: [(3, 27)],
        10: [(4, 28)],
        11: [(4, 27)],
        12: [(5, 26)],
        13: [(5, 26)],
    }
    crown_set = set()
    for y, segs in crown_spans.items():
        for lx, rx in segs:
            for x in range(lx, rx + 1):
                crown_set.add((x, y))

    for (x, y) in crown_set:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_edge = any(n not in crown_set for n in neighbors) and y < 13
        if is_edge:
            px(img, x, y, FOL[0])
        else:
            base = FOL[3] if (x + y < 22) else (FOL[2] if x < 21 else FOL[1])
            px(img, x, y, base)

    # Sculpted feathery frond puffs across the broad green canopy (top-left lit)
    puffs = [
        # (cx, cy, rx, ry, hi_col, mid_col, sh_col)
        (9, 4, 4, 2, FOL[6], FOL[5], FOL[4]),
        (17, 4, 4, 2, FOL[6], FOL[5], FOL[3]),
        (23, 5, 3, 2, FOL[5], FOL[4], FOL[2]),
        (7, 8, 3, 2, FOL[6], FOL[5], FOL[3]),
        (14, 8, 4, 2, FOL[5], FOL[4], FOL[3]),
        (22, 9, 3, 2, FOL[4], FOL[3], FOL[2]),
        (10, 11, 3, 1, FOL[5], FOL[4], FOL[2]),
        (18, 11, 3, 1, FOL[4], FOL[3], FOL[2]),
    ]
    for cx, cy, rx, ry, c_hi, c_md, c_sh in puffs:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if (x, y) not in crown_set:
                    continue
                # Preserve outer foliage[0] silhouette outline
                if any((nx, ny) not in crown_set for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1)]):
                    continue
                nd = ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2
                if nd <= 1.05:
                    if x <= cx and y <= cy and (x + y) % 2 == 0:
                        px(img, x, y, c_hi)
                    elif y <= cy or x <= cx:
                        px(img, x, y, c_md)
                    else:
                        px(img, x, y, c_sh)

    # Deep frond clefts & crisp feathery highlight tips for 1x readability
    cleft_pts = [
        (13, 5), (14, 5), (12, 6), (19, 6), (20, 6), (11, 9), (17, 9),
        (18, 10), (8, 10), (23, 7), (15, 11), (11, 12), (20, 12),
    ]
    for x, y in cleft_pts:
        if (x, y) in crown_set:
            px(img, x, y, FOL[1])

    sprig_pts = [
        (11, 2), (8, 3), (10, 4), (6, 5), (16, 3), (18, 4),
        (13, 7), (15, 7), (6, 8), (8, 7), (21, 4), (20, 8),
    ]
    for x, y in sprig_pts:
        if (x, y) in crown_set:
            px(img, x, y, FOL[6] if x < 19 else FOL[5])

    # Low willow basket woven front wall & curved front braided rim
    front_spans = {
        14: (2, 29),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (6, 25),
    }
    basket_mask = set()
    for y, (lx, rx) in front_spans.items():
        for x in range(lx, rx + 1):
            if y == 14 and 5 <= x <= 26:
                continue
            basket_mask.add((x, y))
            if x == lx or x == rx or y == 26:
                px(img, x, y, CED[0])
                continue

            # Curved front rim line dips 1px toward the center
            rim_y = 14 if (x <= 5 or x >= 26) else 15
            if y == rim_y or y == rim_y - 1:
                twist = (x + y) % 2 == 0
                if x < 11:
                    col = CED[6] if twist else CED[4]
                elif x < 21:
                    col = CED[5] if twist else CED[3]
                else:
                    col = CED[4] if twist else CED[2]
                px(img, x, y, col)
            elif y == rim_y + 1:
                px(img, x, y, CED[1])
            elif y == 25:
                # Braided foot rim at basket base
                twist = x % 2 == 0
                if x < 12:
                    px(img, x, y, CED[4] if twist else CED[2])
                elif x < 21:
                    px(img, x, y, CED[3] if twist else CED[2])
                else:
                    px(img, x, y, CED[2] if twist else CED[1])
            else:
                # Horizontal wicker weave across curved basket belly
                rib = ((x + (y % 2) * 2) % 4) < 2
                if x < 10:
                    col = CED[5] if rib else CED[3]
                elif x < 20:
                    col = CED[4] if rib else CED[2]
                else:
                    col = CED[3] if rib else CED[1]
                if y >= 23 and col == CED[5]:
                    col = CED[4]
                elif y >= 23 and col == CED[4]:
                    col = CED[3]
                px(img, x, y, col)

    # Top outline along exposed front rim segments between/beside bunches
    px(img, 3, 13, CED[0])
    px(img, 4, 13, CED[0])
    px(img, 27, 13, CED[0])
    px(img, 28, 13, CED[0])
    hline(draw, 11, 12, 14, CED[0])
    hline(draw, 19, 20, 14, CED[0])

    # Three tied carrot bunches leaning forward over the low willow basket rim
    draw_carrot_cone(img, x0=4, top_y=12, right_bias=False, basket_mask=basket_mask)
    draw_carrot_cone(img, x0=12, top_y=13, right_bias=False, basket_mask=basket_mask)
    draw_carrot_cone(img, x0=20, top_y=12, right_bias=True, basket_mask=basket_mask)

    return img


def draw_red_onion(img, x0, y0, is_back, right_shaded=False):
    MAP = PAL["maple"]
    PNK = PAL["pink"]
    STR = PAL["straw"]

    O_OUT = MAP[0]
    C_SH = MAP[1]
    C_DK = MAP[2]
    C_MD = PNK[2]
    C_RD = MAP[3]
    C_LT = PNK[3]
    C_HI = PNK[4]
    if right_shaded:
        C_HI = PNK[3]
        C_LT = PNK[2]

    # Plump 6x6 rounded red onion bulb with longitudinal skin shading
    bulb = [
        [None, O_OUT, O_OUT, O_OUT, O_OUT, None],
        [O_OUT, C_HI, C_LT, C_MD, C_DK, O_OUT],
        [O_OUT, C_LT, C_MD, C_RD, C_DK, O_OUT],
        [O_OUT, C_MD, C_RD, C_DK, C_SH, O_OUT],
        [O_OUT, C_DK, C_DK, C_SH, C_SH, O_OUT],
        [None, O_OUT, O_OUT, O_OUT, O_OUT, None],
    ]
    for dy, row in enumerate(bulb):
        for dx, col in enumerate(row):
            if col is not None:
                px(img, x0 + dx, y0 + dy, col)

    # Dry papery neck tucking into the straw braid & tiny root accent on opposite side
    if is_back:
        px(img, x0 + 2, y0 + 5, STR[3])
        px(img, x0 + 3, y0 + 5, STR[2])
        px(img, x0 + 2, y0, MAP[0])
    else:
        px(img, x0 + 2, y0, STR[4])
        px(img, x0 + 3, y0, STR[2])
        px(img, x0 + 3, y0 - 1, STR[3])


def build_braided_onions():
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    INK = PAL["ink"]
    PAV = PAL["pavement"]
    WOO = PAL["wood"]
    STR = PAL["straw"]

    # Soft contact shadow beneath the low wooden plank and front-hanging bulbs
    hline(draw, 2, 29, 14, PAV[0])
    hline(draw, 4, 27, 14, INK[0])

    # Low wooden plank in strict 3/4 top-down perspective (top plane y=4..10, front face y=11..13)
    hline(draw, 2, 29, 3, WOO[0])
    hline(draw, 2, 29, 13, WOO[0])
    vline(draw, 1, 4, 12, WOO[0])
    vline(draw, 30, 4, 12, WOO[0])

    # Top plane of plank with top-left illumination and wood grain lines
    for y in range(4, 11):
        for x in range(2, 30):
            if y == 4:
                col = WOO[6] if x < 18 else WOO[5]
            elif y == 10:
                col = WOO[6] if x < 12 else (WOO[5] if x < 23 else WOO[4])
            else:
                col = WOO[5] if x < 17 else WOO[4]
                if (y == 6 and 4 <= x <= 11) or (y == 8 and 18 <= x <= 26):
                    col = WOO[4] if x < 17 else WOO[3]
                elif y == 5 and 3 <= x <= 8:
                    col = WOO[6]
            px(img, x, y, col)

    # Front vertical thickness face of the low plank (2px wood grain + bottom wood[0] outline)
    for x in range(2, 30):
        c11 = WOO[3] if x < 16 else WOO[2]
        c12 = WOO[2] if x < 13 else WOO[1]
        if x in (9, 21):
            c11 = WOO[2]
            c12 = WOO[1]
        px(img, x, 11, c11)
        px(img, x, 12, c12)

    plank_top_mask = {(x, y) for x in range(2, 30) for y in range(4, 11)}

    # Back-side alternating large red onions (bulging above the curved braid)
    draw_red_onion(img, x0=6, y0=0, is_back=True, right_shaded=False)
    draw_red_onion(img, x0=15, y0=0, is_back=True, right_shaded=True)
    for sx, sy in [(12, 4), (12, 5), (21, 4), (21, 5)]:
        if (sx, sy) in plank_top_mask:
            px(img, sx, sy, WOO[3] if sx < 16 else WOO[2])

    # Thick curved straw braid arching from left (wide) to right (narrow tied loop)
    # Curve center-y rises in the middle (x=10..16) and descends into the tie at x=24
    braid_cols = {
        3: (6, 9),
        4: (6, 9),
        5: (5, 8),
        6: (5, 8),
        7: (5, 8),
        8: (5, 8),
        9: (4, 7),
        10: (4, 7),
        11: (4, 7),
        12: (4, 7),
        13: (4, 7),
        14: (4, 7),
        15: (4, 7),
        16: (5, 8),
        17: (5, 8),
        18: (5, 8),
        19: (5, 8),
        20: (6, 9),
        21: (6, 9),
        22: (6, 8),
        23: (6, 8),
    }
    px(img, 2, 7, STR[0])
    px(img, 2, 8, STR[0])

    for x, (yt, yb) in braid_cols.items():
        px(img, x, yt, STR[0])
        px(img, x, yb, STR[0])
        # Interlocking diagonal plait pattern across the interior rows
        phase = x % 3
        if yb - yt == 3:
            c_up = STR[5] if phase != 2 else STR[3]
            c_lo = STR[4] if phase == 1 else (STR[3] if phase == 0 else STR[2])
            if x >= 19:
                c_up = STR[4] if phase != 2 else STR[2]
                c_lo = STR[3] if phase == 1 else STR[2]
            px(img, x, yt + 1, c_up)
            px(img, x, yt + 2, c_lo)
        else:
            px(img, x, yt + 1, STR[4] if phase != 2 else STR[2])

        if (x, yb + 1) in plank_top_mask:
            px(img, x, yb + 1, WOO[3] if x < 15 else WOO[2])

    # Snug tied binding at narrow end (x=24)
    px(img, 24, 5, STR[0])
    px(img, 24, 6, STR[5])
    px(img, 24, 7, STR[3])
    px(img, 24, 8, STR[1])
    px(img, 24, 9, STR[0])

    # Open tied straw loop at the narrow right end (x=25..29, y=5..9) with visible plank hole
    hline(draw, 25, 28, 5, STR[0])
    hline(draw, 25, 28, 9, STR[0])
    vline(draw, 29, 6, 8, STR[0])
    px(img, 25, 6, STR[5])
    px(img, 26, 6, STR[5])
    px(img, 27, 6, STR[4])
    px(img, 28, 6, STR[3])
    px(img, 25, 7, STR[4])
    px(img, 28, 7, STR[3])
    px(img, 25, 8, STR[3])
    px(img, 26, 8, STR[2])
    px(img, 27, 8, STR[2])
    px(img, 28, 8, STR[1])
    # Open center of loop showing shaded plank top through the hole
    px(img, 26, 7, WOO[2])
    px(img, 27, 7, WOO[2])
    hline(draw, 25, 28, 10, WOO[2])

    # Front-side alternating large red onions (3 bulbs riding the curved braid)
    draw_red_onion(img, x0=2, y0=8, is_back=False, right_shaded=False)
    draw_red_onion(img, x0=10, y0=7, is_back=False, right_shaded=False)
    draw_red_onion(img, x0=18, y0=8, is_back=False, right_shaded=True)

    # Cast shadows from front onions onto the plank top & front edge
    for sx, sy in [(8, 9), (8, 10), (16, 8), (16, 9), (16, 10), (24, 10)]:
        if (sx, sy) in plank_top_mask:
            px(img, sx, sy, WOO[2])
    for sx in (8, 16, 24):
        px(img, sx, 11, WOO[1])

    return img


def build_mushroom_punnet():
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    INK = PAL["ink"]
    PAV = PAL["pavement"]
    CED = PAL["cedar"]
    CRM = PAL["cream"]
    KIN = PAL["kinari"]
    WHT = PAL["white"]

    # Soft contact shadow beneath the shallow pine punnet
    hline(draw, 4, 28, 14, PAV[0])
    hline(draw, 6, 26, 14, INK[0])
    px(img, 28, 13, PAV[0])

    # Shallow pine punnet back rim (peeks through center V-cleft between the two fans)
    hline(draw, 6, 25, 2, CED[0])
    hline(draw, 6, 16, 3, CED[5])
    hline(draw, 17, 25, 3, CED[4])
    hline(draw, 6, 25, 4, CED[1])

    # Shallow pine punnet front rim & slatted pine front/side walls (x=4..27, y=9..13)
    vline(draw, 4, 8, 12, CED[0])
    vline(draw, 27, 8, 12, CED[0])
    hline(draw, 5, 26, 13, CED[0])

    # Front pinewood rim (y=10)
    hline(draw, 5, 12, 10, CED[6])
    hline(draw, 13, 20, 10, CED[5])
    hline(draw, 21, 26, 10, CED[4])

    # Shallow slatted pine front wall (y=11..12) with corner posts & veneer slat lines
    for x in range(5, 27):
        c11 = CED[5] if x < 12 else (CED[4] if x < 20 else CED[3])
        c12 = CED[3] if x < 12 else (CED[2] if x < 20 else CED[1])
        if x in (6, 25):
            c11 = CED[3] if x == 6 else CED[2]
            c12 = CED[2] if x == 6 else CED[1]
        elif x in (13, 19):
            c12 = CED[1] if x == 19 else CED[2]
        px(img, x, 11, c11)
        px(img, x, 12, c12)
    px(img, 5, 11, CED[6])
    px(img, 9, 12, CED[2])
    px(img, 10, 12, CED[2])
    px(img, 16, 11, CED[3])

    # LEFT BROAD FAN OF OYSTER MUSHROOMS (x=1..15, y=1..10)
    # Upper-back broad cream cap L1 (x=4..14, y=1..4)
    hline(draw, 6, 12, 1, CRM[0])
    px(img, 4, 2, CRM[0])
    px(img, 5, 2, CRM[0])
    hline(draw, 6, 10, 2, CRM[6])
    hline(draw, 11, 12, 2, CRM[5])
    px(img, 13, 2, CRM[0])
    hline(draw, 5, 8, 3, CRM[6])
    hline(draw, 9, 11, 3, CRM[5])
    hline(draw, 12, 13, 3, CRM[4])
    px(img, 14, 3, CRM[0])
    hline(draw, 5, 11, 4, CRM[4])
    hline(draw, 12, 13, 4, CRM[3])
    px(img, 14, 4, CRM[0])

    # Outer-left corner-overhanging cream cap L2 (extends to x=1..3 beyond punnet x=4)
    hline(draw, 2, 4, 3, CRM[0])
    vline(draw, 1, 4, 8, CRM[0])
    hline(draw, 7, 9, 4, CRM[2])  # overlap crease onto L1
    hline(draw, 2, 6, 4, CRM[6])
    hline(draw, 2, 5, 5, CRM[6])
    hline(draw, 6, 7, 5, CRM[5])
    px(img, 8, 5, CRM[4])
    # Rolled wavy front lip of L2 cap (y=6)
    px(img, 2, 6, CRM[5])
    px(img, 3, 6, CRM[6])
    px(img, 4, 6, CRM[6])
    px(img, 5, 6, CRM[5])
    px(img, 6, 6, CRM[6])
    px(img, 7, 6, CRM[5])
    px(img, 8, 6, CRM[4])

    # Inner-front overlapping cream cap L3 of Left Fan (x=8..15, y=4..6)
    hline(draw, 9, 11, 4, CRM[2])
    px(img, 15, 5, CRM[0])
    px(img, 15, 6, CRM[0])
    hline(draw, 9, 11, 5, CRM[5])
    hline(draw, 12, 13, 5, CRM[4])
    px(img, 14, 5, CRM[3])
    hline(draw, 9, 12, 6, CRM[5])
    hline(draw, 13, 14, 6, CRM[3])

    # Forward-facing pale pleated gills beneath Left Fan caps (x=2..14, y=7..9)
    for x in range(2, 15):
        ridge = (x % 2 == 1)
        if ridge:
            c7 = WHT[6] if x < 12 else KIN[5]
            c8 = KIN[5] if x < 12 else KIN[4]
            c9 = KIN[4] if x < 12 else KIN[3]
        else:
            c7 = KIN[3] if x == 2 else KIN[2]
            c8 = KIN[2] if x == 2 else KIN[1]
            c9 = KIN[1] if x < 13 else KIN[0]
        px(img, x, 7, c7)
        px(img, x, 8, c8)
        if x >= 5:
            px(img, x, 9, c9)

    # Bottom outline of overhanging left corner gills (x=2..3, y=9) & corner droop onto rim
    px(img, 2, 9, KIN[0])
    px(img, 3, 9, KIN[0])
    px(img, 4, 9, CED[0])
    px(img, 6, 10, KIN[4])
    px(img, 7, 10, KIN[2])
    px(img, 5, 10, CED[3])
    px(img, 8, 10, CED[3])
    px(img, 6, 11, CED[2])
    px(img, 7, 11, CED[2])

    # RIGHT BROAD FAN OF OYSTER MUSHROOMS (x=16..30, y=1..10)
    # Upper-back broad cream cap R1 (x=17..27, y=1..4)
    hline(draw, 19, 25, 1, CRM[0])
    px(img, 18, 2, CRM[0])
    hline(draw, 19, 22, 2, CRM[6])
    hline(draw, 23, 25, 2, CRM[5])
    px(img, 26, 2, CRM[0])
    px(img, 27, 2, CRM[0])
    px(img, 17, 3, CRM[0])
    hline(draw, 18, 21, 3, CRM[5])
    hline(draw, 22, 24, 3, CRM[4])
    hline(draw, 25, 26, 3, CRM[3])
    px(img, 17, 4, CRM[0])
    hline(draw, 18, 22, 4, CRM[4])
    hline(draw, 23, 25, 4, CRM[3])

    # Inner-front overlapping cream cap R2 of Right Fan (x=16..22, y=4..6)
    px(img, 16, 4, CRM[0])
    px(img, 16, 5, CRM[0])
    hline(draw, 18, 21, 4, CRM[2])
    hline(draw, 17, 19, 5, CRM[6])
    hline(draw, 20, 21, 5, CRM[5])
    px(img, 16, 6, CRM[4])
    hline(draw, 17, 19, 6, CRM[5])
    hline(draw, 20, 21, 6, CRM[4])

    # Outer-right corner-overhanging cream cap R3 (extends to x=28..30 beyond punnet x=27)
    hline(draw, 27, 29, 3, CRM[0])
    vline(draw, 30, 4, 8, CRM[0])
    hline(draw, 22, 24, 4, CRM[2])  # overlap crease onto R1
    hline(draw, 25, 27, 4, CRM[5])
    px(img, 28, 4, CRM[4])
    px(img, 29, 4, CRM[3])
    hline(draw, 22, 25, 5, CRM[5])
    hline(draw, 26, 28, 5, CRM[4])
    px(img, 29, 5, CRM[2])
    # Rolled wavy front lip of R3 cap (y=6)
    hline(draw, 22, 24, 6, CRM[5])
    px(img, 25, 6, CRM[4])
    px(img, 26, 6, CRM[5])
    px(img, 27, 6, CRM[4])
    px(img, 28, 6, CRM[3])
    px(img, 29, 6, CRM[2])

    # Central meeting shadow between Left Fan and Right Fan
    vline(draw, 15, 7, 9, KIN[0])

    # Forward-facing pale pleated gills beneath Right Fan caps (x=16..29, y=7..9)
    for x in range(16, 30):
        ridge = (x % 2 == 1)
        if ridge:
            c7 = WHT[6] if x < 24 else KIN[5]
            c8 = KIN[5] if x < 24 else KIN[4]
            c9 = KIN[4] if x < 24 else KIN[3]
        else:
            c7 = KIN[2] if x < 28 else KIN[1]
            c8 = KIN[1]
            c9 = KIN[1] if x < 25 else KIN[0]
        px(img, x, 7, c7)
        px(img, x, 8, c8)
        if x <= 26:
            px(img, x, 9, c9)

    # Bottom outline of overhanging right corner gills (x=28..29, y=9) & corner droop onto rim
    px(img, 28, 9, KIN[0])
    px(img, 29, 9, KIN[0])
    px(img, 27, 9, CED[0])
    px(img, 23, 10, KIN[4])
    px(img, 24, 10, KIN[1])
    px(img, 25, 10, CED[2])
    px(img, 26, 10, CED[2])
    px(img, 23, 11, CED[2])
    px(img, 24, 11, CED[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")

    out_dir = str(pathlib.Path(sys.argv[1]))
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-carrot-cones", (32, 32), build_carrot_cones()),
        ("fa-market-braided-onions", (32, 16), build_braided_onions()),
        ("fa-market-mushroom-punnet", (32, 16), build_mushroom_punnet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()