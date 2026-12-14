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


def hex_to_rgb(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


VALID_RGB = set()
for _shades in PALETTE.values():
    for _hx in _shades:
        VALID_RGB.add(hex_to_rgb(_hx))


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    draw = ImageDraw.Draw(img)
    draw.line([(x1, y), (x2, y)], fill=color)


def spans_to_mask(row_spans):
    mask = set()
    for y, segs in row_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                mask.add((x, y))
    return mask


def is_border(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_small_leaf(img, cx, cy, flip_x=False):
    pts = [
        (0, -2), (-1, -1), (0, -1), (1, -1),
        (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
        (-2, 1), (-1, 1), (0, 1), (1, 1),
        (-1, 2), (0, 2),
    ]
    mask = set()
    for dx, dy in pts:
        sx = -dx if flip_x else dx
        mask.add((cx + sx, cy + dy))
    for x, y in mask:
        if is_border(mask, x, y):
            px(img, x, y, c("foliage", 0))
        else:
            if (x - cx) + (y - cy) <= 0:
                px(img, x, y, c("foliage", 5))
            else:
                px(img, x, y, c("foliage", 3))
    px(img, cx, cy, c("foliage", 6))


def draw_cucumber_loop():
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    hline(img, 7, 24, 30, c("ink", 0))
    hline(img, 4, 27, 29, c("ink", 0))
    hline(img, 3, 28, 28, c("ink", 0))

    # 3/4 soil bed mound at the base
    soil_spans = {
        21: [(8, 23)],
        22: [(5, 26)],
        23: [(4, 27)],
        24: [(3, 28)],
        25: [(3, 28)],
        26: [(3, 28)],
        27: [(4, 27)],
        28: [(6, 25)],
    }
    soil_mask = spans_to_mask(soil_spans)
    for x, y in soil_mask:
        if is_border(soil_mask, x, y):
            px(img, x, y, c("soil", 0))
        elif y <= 24:
            # Top plane of soil mound
            if x <= 15 and y <= 23:
                shade = 4 if rng.random() > 0.22 else 5
            elif x <= 21:
                shade = 3 if rng.random() > 0.25 else 4
            else:
                shade = 2 if rng.random() > 0.3 else 3
            px(img, x, y, c("soil", shade))
        else:
            # Front face of soil mound
            if y == 27 or x >= 22:
                shade = 1
            elif x <= 14 and y == 25:
                shade = 3 if (x + y) % 3 == 0 else 2
            else:
                shade = 2 if (x + y) % 2 == 0 else 1
            px(img, x, y, c("soil", shade))

    # Dark soil sockets where willow hoop ends anchor in dirt
    for sx in (5, 6, 7, 8, 23, 24, 25, 26):
        px(img, sx, 24, c("soil", 1))
    for sx in (6, 7, 24, 25):
        px(img, sx, 24, c("soil", 0))

    # Single low willow hoop (4px wide rod arching from left soil to right soil)
    hoop_mask = set()
    for y in range(2, 15):
        for x in range(4, 28):
            r = math.hypot((x - 15.5) / 10.3, (y - 14.5) / 11.2)
            if 0.72 <= r <= 1.03:
                hoop_mask.add((x, y))
    for y in range(15, 24):
        for x in (5, 6, 7, 8, 23, 24, 25, 26):
            hoop_mask.add((x, y))

    hoop_interior = set()
    for x, y in hoop_mask:
        if y == 23 and x in (6, 7, 24, 25):
            hoop_interior.add((x, y))
        elif not is_border(hoop_mask, x, y):
            hoop_interior.add((x, y))

    for x, y in hoop_mask:
        if (x, y) not in hoop_interior:
            px(img, x, y, c("wood", 0))
        else:
            lit_edge = ((x - 1, y) not in hoop_interior) or ((x, y - 1) not in hoop_interior)
            if lit_edge:
                if x + y <= 23:
                    px(img, x, y, c("cedar", 5))
                elif x <= 20:
                    px(img, x, y, c("wood", 5))
                else:
                    px(img, x, y, c("wood", 4))
            else:
                if x >= 22 or y >= 18:
                    px(img, x, y, c("wood", 2))
                else:
                    px(img, x, y, c("wood", 3))

    # Vine wrapping segments along the willow hoop (leaving bare willow clearly visible)
    vine_wraps = [
        # Lower-left wrap
        (6, 19), (7, 19), (7, 20), (8, 20), (6, 20),
        # Upper-left wrap
        (6, 11), (7, 11), (7, 10), (8, 10), (8, 9), (9, 8), (9, 7), (10, 7),
        # Top arch wrap
        (14, 4), (15, 4), (15, 5), (16, 5), (17, 5),
        # Upper-right wrap
        (21, 6), (22, 7), (22, 8), (23, 8), (23, 9), (24, 10),
        # Lower-right wrap
        (24, 18), (25, 18), (24, 19), (23, 19),
    ]
    for idx, (vx, vy) in enumerate(vine_wraps):
        px(img, vx, vy, c("foliage", 4 if idx % 2 == 0 else 3))
        if (vx - 1, vy) not in hoop_mask:
            px(img, vx - 1, vy, c("foliage", 0))

    # Small vine leaves and yellow cucumber blossoms on the upper hoop
    draw_small_leaf(img, 5, 8, flip_x=False)
    draw_small_leaf(img, 14, 3, flip_x=False)
    draw_small_leaf(img, 26, 8, flip_x=True)

    # Small yellow blossoms nestled on upper foliage
    for bx, by in ((9, 5), (22, 6)):
        b_pts = [(bx, by), (bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)]
        for px_x, px_y in b_pts:
            for nx, ny in ((px_x - 1, px_y), (px_x + 1, px_y), (px_x, px_y - 1), (px_x, px_y + 1)):
                if 0 <= nx < 32 and 0 <= ny < 32 and img.getpixel((nx, ny))[3] == 0:
                    px(img, nx, ny, c("yellow", 0))
        px(img, bx - 1, by, c("yellow", 5))
        px(img, bx, by - 1, c("yellow", 5))
        px(img, bx + 1, by, c("yellow", 4))
        px(img, bx, by + 1, c("yellow", 3))
        px(img, bx, by, c("orange", 3))

    # Two thick curved cucumbers framing the open transparent middle (x=13..18, y=8..20)
    left_cuke_spans = {
        9: [(8, 10)],
        10: [(7, 11)],
        11: [(6, 11)],
        12: [(6, 11)],
        13: [(6, 11)],
        14: [(6, 11)],
        15: [(6, 11)],
        16: [(6, 11)],
        17: [(7, 12)],
        18: [(7, 12)],
        19: [(8, 12)],
        20: [(8, 12)],
        21: [(9, 11)],
    }
    right_cuke_spans = {
        9: [(21, 23)],
        10: [(20, 24)],
        11: [(20, 25)],
        12: [(20, 25)],
        13: [(20, 25)],
        14: [(20, 25)],
        15: [(20, 25)],
        16: [(20, 25)],
        17: [(19, 24)],
        18: [(19, 24)],
        19: [(19, 23)],
        20: [(19, 23)],
        21: [(20, 22)],
    }

    for spans, stem_x, scar_pt in (
        (left_cuke_spans, 9, (10, 20)),
        (right_cuke_spans, 22, (21, 20)),
    ):
        # Short hanging stem
        px(img, stem_x - 1, 8, c("foliage", 0))
        px(img, stem_x, 8, c("foliage", 3))
        px(img, stem_x + 1, 8, c("foliage", 0))

        cmask = spans_to_mask(spans)
        for y, segs in spans.items():
            x1, x2 = segs[0]
            for x in range(x1, x2 + 1):
                if is_border(cmask, x, y):
                    px(img, x, y, c("green", 0))
                else:
                    iw = max(1, (x2 - 1) - (x1 + 1))
                    u = (x - (x1 + 1)) / iw
                    if u <= 0.26:
                        shade = 4 if y <= 17 else 3
                    elif u <= 0.56:
                        shade = 3
                    elif u <= 0.82:
                        shade = 2
                    else:
                        shade = 1
                    if y >= 19 and shade > 1:
                        shade -= 1
                    px(img, x, y, c("green", shade))

        # Glossy cucumber highlight & subtle bumpy spine specks (top-left lit)
        hx = spans[12][0][0] + 1
        px(img, hx, 11, c("green", 5))
        px(img, hx, 12, c("green", 5))
        px(img, hx, 15, c("green", 5))
        px(img, hx + 1, 14, c("green", 4))
        px(img, spans[17][0][0] + 1, 17, c("green", 4))
        # Pale blossom-end scar dot
        px(img, scar_pt[0], scar_pt[1], c("straw", 4))

    # One broad leaf resting on the soil in front
    front_leaf_spans = {
        21: [(11, 16)],
        22: [(10, 19)],
        23: [(10, 21)],
        24: [(10, 22)],
        25: [(10, 22)],
        26: [(11, 21)],
        27: [(13, 19)],
        28: [(15, 17)],
    }
    fmask = spans_to_mask(front_leaf_spans)

    # Contact shadow of front leaf on soil
    for x, y in fmask:
        if (x + 1, y + 1) in soil_mask and (x + 1, y + 1) not in fmask:
            px(img, x + 1, y + 1, c("soil", 0))

    # Leaf petiole connecting toward vine base
    px(img, 9, 21, c("foliage", 4))
    px(img, 9, 22, c("foliage", 0))
    px(img, 8, 21, c("foliage", 3))
    px(img, 8, 22, c("foliage", 0))

    for x, y in fmask:
        if is_border(fmask, x, y):
            px(img, x, y, c("foliage", 0))
        else:
            score = (x - 10) * 0.7 + (y - 21) * 1.1
            if score <= 3.6:
                px(img, x, y, c("foliage", 5))
            elif score <= 6.5:
                px(img, x, y, c("foliage", 4))
            elif score <= 8.8:
                px(img, x, y, c("foliage", 3))
            else:
                px(img, x, y, c("foliage", 2))

    # Broad palmate leaf veins
    for vx, vy in ((11, 22), (12, 23), (13, 23), (14, 24), (15, 25), (16, 26), (15, 23), (17, 23), (13, 25)):
        if (vx, vy) in fmask and not is_border(fmask, vx, vy):
            px(img, vx, vy, c("foliage", 6))

    return img


def draw_cantaloupe_stump():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Ground contact shadow
    hline(img, 3, 28, 15, c("darkwood", 0))
    hline(img, 2, 12, 14, c("darkwood", 0))
    hline(img, 19, 29, 14, c("darkwood", 0))

    # Low split stump with left and right fork horns and flaring root base
    stump_spans = {
        4: [(4, 7), (24, 27)],
        5: [(3, 8), (23, 28)],
        6: [(3, 9), (22, 28)],
        7: [(3, 9), (22, 28)],
        8: [(3, 10), (21, 28)],
        9: [(3, 11), (20, 28)],
        10: [(3, 28)],
        11: [(3, 28)],
        12: [(2, 29)],
        13: [(2, 29)],
        14: [(2, 6), (8, 14), (17, 23), (25, 29)],
    }
    stump_mask = spans_to_mask(stump_spans)

    for x, y in stump_mask:
        if is_border(stump_mask, x, y):
            px(img, x, y, c("wood", 0))
        else:
            # 3/4 top cut & inner split heartwood planes on both fork horns
            if y == 5 and 4 <= x <= 7:
                px(img, x, y, c("cedar", 6 if x in (5, 6) else 5))
            elif y == 6 and 4 <= x <= 8:
                px(img, x, y, c("cedar", 5 if x <= 6 else 4))
            elif y == 7 and 6 <= x <= 8:
                px(img, x, y, c("cedar", 4 if x == 6 else 3))
            elif y == 8 and 7 <= x <= 9:
                px(img, x, y, c("cedar", 3 if x == 7 else 2))
            elif y == 5 and 24 <= x <= 27:
                px(img, x, y, c("cedar", 5 if x == 25 else 4))
            elif y == 6 and 23 <= x <= 27:
                px(img, x, y, c("cedar", 4 if x <= 25 else 3))
            elif y == 7 and 23 <= x <= 25:
                px(img, x, y, c("cedar", 4 if x == 23 else 3))
            elif y == 8 and 22 <= x <= 24:
                px(img, x, y, c("cedar", 3 if x == 22 else 2))
            else:
                # Vertical rough bark ridges shaded top-left to bottom-right
                ridge_table = [4, 3, 5, 2, 4, 1, 3, 2]
                base = ridge_table[x % 8]
                if x >= 21:
                    base = max(1, base - 1)
                if x >= 25 or y >= 13:
                    base = max(1, base - 1)
                px(img, x, y, c("wood", base))

    # Central vertical split crack in the stump fork below the melon
    for sy in range(10, 14):
        px(img, 15, sy, c("darkwood", 0))
        px(img, 16, sy, c("wood", 0))
    px(img, 14, 10, c("cedar", 3))
    px(img, 14, 11, c("cedar", 2))
    px(img, 17, 10, c("cedar", 2))
    px(img, 17, 11, c("cedar", 1))

    # Small upper-left vine curl resting on the left fork
    for vx, vy, sh in ((7, 6, 0), (8, 5, 0), (8, 6, 5), (8, 7, 4), (7, 7, 0)):
        px(img, vx, vy, c("foliage", sh))

    # Squat golden cantaloupe sitting in the fork (14px wide x 11px tall)
    melon_spans = {
        0: [(13, 18)],
        1: [(11, 20)],
        2: [(10, 21)],
        3: [(9, 22)],
        4: [(9, 22)],
        5: [(9, 22)],
        6: [(9, 22)],
        7: [(9, 22)],
        8: [(10, 21)],
        9: [(11, 20)],
        10: [(13, 18)],
    }
    melon_mask = spans_to_mask(melon_spans)

    for x, y in melon_mask:
        if is_border(melon_mask, x, y):
            if x + y <= 23:
                px(img, x, y, c("yellow", 0))
            else:
                px(img, x, y, c("orange", 0))
        else:
            d = math.hypot((x - 13.2) * 0.85, (y - 3.2) * 1.15)
            if d < 2.6:
                px(img, x, y, c("yellow", 5))
            elif d < 4.8:
                px(img, x, y, c("yellow", 4))
            elif d < 6.6:
                px(img, x, y, c("yellow", 3) if y <= 5 else c("orange", 4))
            elif d < 8.4:
                px(img, x, y, c("orange", 3))
            else:
                px(img, x, y, c("orange", 2))

    # Radiating rib grooves visible from 3/4 top-down view around crown (15.5, 3)
    lit_grooves = [
        (14, 2), (13, 1),
        (13, 3), (12, 3), (11, 4), (10, 5),
        (14, 4), (13, 5), (12, 6),
    ]
    mid_grooves = [
        (17, 2), (18, 1),
        (12, 7), (12, 8),
        (16, 4), (16, 5), (16, 6),
        (18, 3), (20, 4),
    ]
    dark_grooves = [
        (16, 7), (16, 8), (15, 9),
        (18, 4), (19, 5), (19, 6), (19, 7), (18, 8),
        (21, 5), (21, 6),
    ]
    for gx, gy in lit_grooves:
        if (gx, gy) in melon_mask and not is_border(melon_mask, gx, gy):
            px(img, gx, gy, c("orange", 2))
    for gx, gy in mid_grooves:
        if (gx, gy) in melon_mask and not is_border(melon_mask, gx, gy):
            px(img, gx, gy, c("yellow", 1))
    for gx, gy in dark_grooves:
        if (gx, gy) in melon_mask and not is_border(melon_mask, gx, gy):
            px(img, gx, gy, c("orange", 1))

    # Raised rib-crest golden highlights between the grooves
    for hx, hy in ((15, 1), (11, 2), (10, 3), (12, 4), (11, 5), (11, 6), (15, 4), (14, 5), (14, 6)):
        px(img, hx, hy, c("yellow", 5))
    for hx, hy in ((16, 1), (15, 5), (15, 6), (14, 7), (17, 4), (17, 5)):
        px(img, hx, hy, c("yellow", 4))
    for hx, hy in ((17, 6), (18, 6), (14, 8), (15, 8)):
        px(img, hx, hy, c("orange", 4))
    # Subtle netted rind specks
    px(img, 13, 6, c("straw", 4))
    px(img, 18, 5, c("straw", 4))

    # Top stem dimple and curly dry vine stem
    px(img, 15, 3, c("yellow", 1))
    px(img, 16, 3, c("orange", 1))
    px(img, 15, 2, c("foliage", 3))
    px(img, 16, 2, c("straw", 3))

    # Broad vine leaf trailing over the bark in front
    leaf_spans = {
        9: [(12, 14)],
        10: [(10, 16)],
        11: [(9, 17)],
        12: [(9, 17)],
        13: [(10, 16)],
        14: [(11, 14)],
    }
    leaf_mask = spans_to_mask(leaf_spans)

    # 1px drop shadow cast onto the front bark
    for lx, ly in leaf_mask:
        if (lx + 1, ly + 1) in stump_mask and (lx + 1, ly + 1) not in leaf_mask:
            px(img, lx + 1, ly + 1, c("darkwood", 0))

    for lx, ly in leaf_mask:
        if is_border(leaf_mask, lx, ly):
            px(img, lx, ly, c("foliage", 0))
        else:
            if lx <= 13 and ly <= 12:
                px(img, lx, ly, c("foliage", 5 if lx + ly <= 23 else 4))
            else:
                px(img, lx, ly, c("foliage", 3 if ly <= 12 else 2))

    # Leaf midrib vein highlight
    px(img, 13, 10, c("foliage", 6))
    px(img, 13, 11, c("foliage", 6))
    px(img, 12, 12, c("foliage", 6))

    return img


def draw_parsnip_from_spans(img, spans, ring_rows):
    mask = spans_to_mask(spans)
    for y, segs in spans.items():
        x1, x2 = segs[0]
        for x in range(x1, x2 + 1):
            if is_border(mask, x, y):
                px(img, x, y, c("cream", 0))
            else:
                ix1 = x1 + 1
                ix2 = x2 - 1
                iw = ix2 - ix1 + 1
                pos = x - ix1
                if iw == 1:
                    shade = 5
                elif iw == 2:
                    shade = 5 if pos == 0 else 3
                elif iw == 3:
                    shade = (6, 4, 2)[pos]
                elif iw == 4:
                    shade = (6, 5, 3, 2)[pos]
                elif iw == 5:
                    shade = (5, 6, 4, 3, 1)[pos]
                else:
                    table = (5, 6, 5, 4, 2, 1, 1)
                    shade = table[min(pos, len(table) - 1)]
                px(img, x, y, c("cream", shade))

    # Characteristic horizontal parsnip root-ring lenticels
    for ry in ring_rows:
        if ry in spans:
            x1, x2 = spans[ry][0]
            if x2 - x1 >= 4:
                mid = (x1 + x2) // 2
                px(img, mid, ry, c("cream", 2))
                if mid + 1 < x2:
                    px(img, mid + 1, ry, c("cream", 1))


def draw_parsnip_sack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    hline(img, 9, 22, 30, c("ink", 0))
    hline(img, 6, 25, 29, c("ink", 0))
    hline(img, 5, 26, 28, c("ink", 0))

    # Short plump lower burlap sack belly
    sack_spans = {
        19: [(6, 25)],
        20: [(6, 25)],
        21: [(5, 26)],
        22: [(5, 26)],
        23: [(5, 26)],
        24: [(5, 26)],
        25: [(5, 26)],
        26: [(4, 27)],
        27: [(4, 27)],
        28: [(6, 25)],
    }
    sack_mask = spans_to_mask(sack_spans)

    for x, y in sack_mask:
        if is_border(sack_mask, x, y):
            px(img, x, y, c("wood", 0))
        elif y <= 21:
            px(img, x, y, c("cedar", 0 if y == 21 else 1))
        else:
            weave = (x + y) & 1
            if x <= 12 and y <= 25:
                shade = 5 if weave == 0 else 4
            elif x <= 18 and y <= 26:
                shade = 4 if weave == 0 else 3
            elif x <= 22 and y <= 26:
                shade = 3 if weave == 0 else 2
            else:
                shade = 2 if weave == 0 else 1
            px(img, x, y, c("cedar", shade))

    # Sunlit burlap weave highlights & bottom corner gathering folds
    for hx, hy in ((8, 23), (10, 23), (7, 24), (9, 25)):
        px(img, hx, hy, c("cedar", 6))
    for fx, fy, sh in ((6, 26, 2), (7, 25, 2), (25, 26, 0), (24, 25, 0), (23, 24, 1)):
        px(img, fx, fy, c("cedar", sh))

    # Back arc of the 3/4 open rolled brown cuff and dark sack cavity
    back_cuff_spans = {
        13: [(9, 22)],
        14: [(7, 24)],
        15: [(5, 26)],
        16: [(5, 26)],
        17: [(5, 26)],
        18: [(6, 25)],
    }
    bc_mask = spans_to_mask(back_cuff_spans)
    for x, y in bc_mask:
        if is_border(bc_mask, x, y):
            px(img, x, y, c("wood", 0))
        elif y == 14:
            px(img, x, y, c("wood", 5 if x <= 14 else (4 if x <= 20 else 3)))
        elif y == 15 and (x <= 7 or x >= 24):
            px(img, x, y, c("wood", 4 if x <= 7 else 2))
        else:
            px(img, x, y, c("wood", 1 if y == 15 else 0))

    # Green parsnip leaf tufts tucked down inside the open sack around the root crowns
    leaf_tufts = [
        (7, 15, 4), (8, 15, 5), (7, 16, 3), (6, 15, 0), (7, 14, 0), (8, 14, 0),
        (24, 15, 3), (23, 15, 4), (24, 16, 2), (25, 15, 0), (24, 14, 0), (23, 14, 0),
    ]
    for lx, ly, sh in leaf_tufts:
        px(img, lx, ly, c("foliage", sh))

    # Three ivory parsnips leaf-ends-down, thick crowns tapering upward in a fan
    left_parsnip = {
        2: [(4, 4)],
        3: [(4, 5)],
        4: [(4, 6)],
        5: [(5, 7)],
        6: [(5, 8)],
        7: [(5, 8)],
        8: [(5, 9)],
        9: [(6, 10)],
        10: [(6, 10)],
        11: [(6, 11)],
        12: [(7, 12)],
        13: [(7, 12)],
        14: [(7, 13)],
        15: [(7, 13)],
        16: [(8, 13)],
        17: [(8, 13)],
        18: [(8, 13)],
    }
    right_parsnip = {
        2: [(27, 27)],
        3: [(26, 27)],
        4: [(25, 27)],
        5: [(24, 26)],
        6: [(23, 26)],
        7: [(23, 26)],
        8: [(22, 26)],
        9: [(21, 25)],
        10: [(21, 25)],
        11: [(20, 25)],
        12: [(19, 24)],
        13: [(19, 24)],
        14: [(18, 24)],
        15: [(18, 24)],
        16: [(18, 23)],
        17: [(18, 23)],
        18: [(18, 23)],
    }
    center_parsnip = {
        1: [(16, 16)],
        2: [(15, 16)],
        3: [(14, 16)],
        4: [(14, 16)],
        5: [(14, 17)],
        6: [(14, 17)],
        7: [(14, 17)],
        8: [(13, 17)],
        9: [(13, 18)],
        10: [(13, 18)],
        11: [(13, 18)],
        12: [(12, 18)],
        13: [(12, 19)],
        14: [(12, 19)],
        15: [(12, 19)],
        16: [(12, 19)],
        17: [(13, 18)],
        18: [(13, 18)],
    }

    draw_parsnip_from_spans(img, left_parsnip, ring_rows=(8, 11, 14))
    draw_parsnip_from_spans(img, right_parsnip, ring_rows=(8, 11, 14))
    draw_parsnip_from_spans(img, center_parsnip, ring_rows=(7, 10, 13, 15))

    # Small peeking green leaf-crown stalks tucked between the parsnip shoulders
    for lx, ly, sh in ((11, 16, 4), (12, 16, 3), (19, 16, 3), (20, 16, 2)):
        px(img, lx, ly, c("foliage", sh))

    # Front rim of the rolled brown cuff wrapping in front of the parsnip bases
    cuff_cols = {}
    for x in range(4, 28):
        if x in (4, 27):
            cuff_cols[x] = (15, 18)
        elif x in (5, 26):
            cuff_cols[x] = (15, 19)
        elif x in (6, 7, 24, 25):
            cuff_cols[x] = (16, 19)
        elif x in (8, 9, 10, 21, 22, 23):
            cuff_cols[x] = (16, 20)
        else:
            cuff_cols[x] = (17, 21)

    cuff_mask = set()
    for x, (yt, yb) in cuff_cols.items():
        for y in range(yt, yb + 1):
            cuff_mask.add((x, y))

    for x, (yt, yb) in cuff_cols.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (4, 27) or is_border(cuff_mask, x, y):
                px(img, x, y, c("wood", 0))
            else:
                dy = y - yt
                twist = ((x + y) % 5 == 0)
                if dy == 1:
                    if x <= 14:
                        px(img, x, y, c("cha", 6) if not twist else c("wood", 5))
                    elif x <= 20:
                        px(img, x, y, c("wood", 6) if not twist else c("wood", 4))
                    else:
                        px(img, x, y, c("wood", 5) if not twist else c("wood", 3))
                elif dy == 2:
                    if x <= 13:
                        px(img, x, y, c("wood", 5) if not twist else c("wood", 3))
                    elif x <= 20:
                        px(img, x, y, c("wood", 4) if not twist else c("wood", 2))
                    else:
                        px(img, x, y, c("wood", 3) if not twist else c("wood", 1))
                else:
                    if x <= 13:
                        px(img, x, y, c("wood", 3))
                    elif x <= 20:
                        px(img, x, y, c("wood", 2))
                    else:
                        px(img, x, y, c("wood", 1))

    return img


def validate_sprite(sprite_id, img, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-cucumber-loop", (32, 32), draw_cucumber_loop()),
        ("fa-garden-cantaloupe-stump", (32, 16), draw_cantaloupe_stump()),
        ("fa-garden-parsnip-sack", (32, 32), draw_parsnip_sack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()