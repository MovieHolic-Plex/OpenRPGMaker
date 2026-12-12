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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def spans_to_mask(row_spans):
    mask = set()
    for y, spans in row_spans.items():
        if isinstance(spans[0], int):
            spans = [spans]
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                mask.add((x, y))
    return mask


def render_region(img, mask, outline_color, shade_fn, open_edges=None):
    if open_edges is None:
        open_edges = set()
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask and (nx, ny) not in open_edges:
                is_border = True
                break
        if is_border:
            put(img, x, y, outline_color)
        else:
            put(img, x, y, shade_fn(x, y))


def draw_magic_bean_pillow_bed():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    F = PAL["foliage"]
    C = PAL["cream"]
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["ink"][0]

    # 1. Soft opaque ground contact shadow
    hline(img, 6, 28, 28, SH_OUT)
    hline(img, 8, 26, 28, SH_IN)
    hline(img, 8, 27, 29, SH_OUT)
    hline(img, 10, 25, 29, SH_IN)
    hline(img, 11, 24, 30, SH_OUT)

    # 2. Plump green kidney-bean low bed body (3/4 top-down view)
    bean_rows = {
        11: [(7, 13), (19, 25)],
        12: (5, 27),
        13: (4, 28),
        14: (3, 29),
        15: (3, 29),
        16: (3, 29),
        17: (3, 29),
        18: (3, 29),
        19: (3, 29),
        20: (3, 29),
        21: (3, 29),
        22: (3, 29),
        23: (4, 28),
        24: (4, 28),
        25: (5, 27),
        26: (6, 26),
        27: (8, 24),
        28: (11, 21),
    }
    bean_mask = spans_to_mask(bean_rows)

    def shade_bean(x, y):
        # Top plane rim of the bean hull (y=12..19)
        if y <= 19:
            if y == 12:
                return F[5] if x <= 16 else F[4]
            if x <= 6:
                return F[5] if y <= 16 else F[4]
            if x >= 26:
                return F[3] if y <= 16 else F[2]
            return F[4]
        # Front lip ridge catching top-left light right in front of the mattress
        if y == 20:
            if 7 <= x <= 12 or 15 <= x <= 17:
                return F[6]
            if x <= 22:
                return F[5]
            return F[4] if x <= 25 else F[3]
        # Plump rounded front belly of the bean (y=21..27)
        if y == 21:
            if 6 <= x <= 11:
                return F[5]
            if x <= 23:
                return F[4]
            return F[3]
        if y in (22, 23):
            # Subtle twin seed-swell contours on the plump bean front
            if y == 22 and ((7 <= x <= 11) or (16 <= x <= 20)):
                return F[4] if x >= 16 else F[5]
            if x == 14 and y == 23:
                return F[2]
            if x <= 8:
                return F[4]
            if x <= 21:
                return F[3]
            return F[2]
        if y == 24:
            if x <= 19:
                return F[3] if x <= 11 else F[2]
            return F[2] if x <= 23 else F[1]
        if y == 25:
            return F[2] if x <= 17 else F[1]
        return F[1]

    render_region(img, bean_mask, F[0], shade_bean)

    # 3. Split cream mattress nestled down the middle of the bean top plane
    # Top plane spans y=13..19, x=6..26 with a crisp central split along y=16
    for y in range(13, 20):
        x_start = 7 if y in (13, 19) else 6
        x_end = 25 if y in (13, 19) else 26
        for x in range(x_start, x_end + 1):
            # Perimeter outline of cream mattress using dark cream shades
            if y == 13:
                # Slight head-pillow puff on left (x=8..11)
                if 8 <= x <= 11:
                    put(img, x, y, C[1])
                    put(img, x, 12, C[0])
                else:
                    put(img, x, y, C[1] if x <= 18 else C[0])
                continue
            if y == 19:
                put(img, x, y, C[0])
                continue
            if x == x_start:
                put(img, x, y, C[1] if y <= 16 else C[0])
                continue
            if x == x_end:
                put(img, x, y, C[0])
                continue

            # Central lengthwise split right down the middle (y=16)
            if y == 16:
                if x in (7, 25):
                    put(img, x, y, C[1])
                else:
                    put(img, x, y, C[0])
                continue

            # Upper split cushion half (y=14..15)
            if y == 14:
                if 8 <= x <= 11:
                    put(img, x, 13, C[6])
                    put(img, x, y, C[6])
                elif x == 12:
                    put(img, x, y, C[4])  # subtle head-pillow bolster seam
                elif x <= 19:
                    put(img, x, y, C[6] if x <= 16 else C[5])
                elif x <= 23:
                    put(img, x, y, C[5])
                else:
                    put(img, x, y, C[4])
            elif y == 15:
                if 7 <= x <= 11:
                    put(img, x, y, C[5])
                elif x == 12:
                    put(img, x, y, C[3])
                elif x <= 20:
                    put(img, x, y, C[4])
                elif x <= 23:
                    put(img, x, y, C[3])
                else:
                    put(img, x, y, C[2])

            # Lower split cushion half (y=17..18)
            elif y == 17:
                if 8 <= x <= 11:
                    put(img, x, y, C[6])
                elif x == 12:
                    put(img, x, y, C[4])
                elif x <= 19:
                    put(img, x, y, C[5])
                elif x <= 23:
                    put(img, x, y, C[4])
                else:
                    put(img, x, y, C[3])
            elif y == 18:
                if 7 <= x <= 11:
                    put(img, x, y, C[4])
                elif x == 12:
                    put(img, x, y, C[2])
                elif x <= 19:
                    put(img, x, y, C[3])
                else:
                    put(img, x, y, C[2])

    # Small pinched cotyledon end-notches at left and right ends of the split
    put(img, 7, 15, C[2])
    put(img, 7, 17, C[3])
    put(img, 25, 15, C[1])
    put(img, 25, 17, C[1])

    # 4. Sprout stem & two broad sprout leaves rising at the head (left end)
    # Sturdy sprout stem emerging from the head cleft of the bean
    stem_rows = {
        9: (5, 7),
        10: (5, 7),
        11: (4, 7),
        12: (4, 7),
        13: (4, 6),
        14: (5, 6),
    }
    for y, (x1, x2) in stem_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1:
                put(img, x, y, F[0])
            elif x == x2 and y <= 12:
                put(img, x, y, F[0])
            else:
                put(img, x, y, F[5] if x == 5 else F[3])

    # Broad Sprout Leaf 1 (fanning up-left at the head, x=1..6, y=3..10)
    left_leaf_rows = {
        3: (2, 5),
        4: (1, 6),
        5: (1, 6),
        6: (1, 6),
        7: (1, 6),
        8: (2, 6),
        9: (3, 6),
        10: (4, 6),
    }
    left_leaf_mask = spans_to_mask(left_leaf_rows)

    def shade_left_leaf(x, y):
        # Bright central midrib vein running from (5,9) to (2,4)
        if (x, y) in ((5, 9), (4, 8), (4, 7), (3, 6), (3, 5), (2, 4)):
            return F[6]
        if y <= 5:
            return F[5]
        if x <= 3:
            return F[4] if y <= 7 else F[3]
        return F[4] if y <= 7 else F[3]

    render_region(
        img,
        left_leaf_mask,
        F[0],
        shade_left_leaf,
        open_edges={(5, 11)},
    )

    # Broad Sprout Leaf 2 (arching tall and broad over the head, x=8..16, y=1..10)
    right_leaf_rows = {
        1: (11, 14),
        2: (9, 15),
        3: (8, 16),
        4: (8, 16),
        5: (8, 16),
        6: (8, 15),
        7: (8, 14),
        8: (7, 13),
        9: (6, 11),
        10: (5, 9),
    }
    right_leaf_mask = spans_to_mask(right_leaf_rows)

    def shade_right_leaf(x, y):
        # Central midrib vein curving from (7,9) up-right to (14,3)
        if (x, y) in ((7, 9), (8, 8), (9, 7), (10, 6), (11, 5), (12, 4), (13, 3), (14, 3)):
            return F[6]
        # Top-left half of leaf catches direct light
        if y <= 3:
            return F[6] if x <= 12 else F[5]
        if x - (14 - y) <= 2:
            return F[5]
        if y >= 7 and x >= 11:
            return F[3]
        return F[4] if y <= 6 else F[3]

    render_region(
        img,
        right_leaf_mask,
        F[0],
        shade_right_leaf,
        open_edges={(5, 11), (6, 11)},
    )

    return img


def draw_lightning_leg_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    N = PAL["navy"]
    Y = PAL["yellow"]
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["ink"][0]

    # 1. Soft opaque ground contact shadows under the two lightning bolt feet
    hline(img, 3, 8, 29, SH_OUT)
    hline(img, 4, 7, 29, SH_IN)
    hline(img, 4, 8, 30, SH_OUT)
    hline(img, 5, 7, 30, SH_IN)

    hline(img, 23, 28, 29, SH_OUT)
    hline(img, 24, 27, 29, SH_IN)
    hline(img, 23, 27, 30, SH_OUT)
    hline(img, 24, 26, 30, SH_IN)

    # 2. Two thick golden lightning bolts clearly separated beneath the seat
    left_bolt_rows = {
        16: (8, 13),
        17: (7, 12),
        18: (6, 11),
        19: (5, 10),
        20: (4, 13),
        21: (4, 13),
        22: (4, 13),
        23: (7, 12),
        24: (7, 11),
        25: (6, 10),
        26: (6, 9),
        27: (5, 8),
        28: (4, 7),
        29: (4, 6),
    }
    left_bolt_mask = spans_to_mask(left_bolt_rows)
    left_open_top = {(x, 15) for x in range(9, 13)}

    def shade_left_bolt(x, y):
        # Cast shadow directly beneath the dark blue seat overhang
        if y == 16:
            return Y[2] if x <= 10 else Y[1]
        # Horizontal zig shelf at y=21: right half faces straight up into light
        if y == 21:
            if x >= 9:
                return Y[5] if x <= 11 else Y[4]
            if x == 5:
                return Y[5]
            return Y[4] if x <= 7 else Y[3]
        # Upper diagonal shaft (y=17..20)
        if y <= 20:
            x_min = left_bolt_rows[y][0]
            if x == x_min + 1:
                return Y[5] if y >= 19 else Y[4]
            if x >= 10:
                return Y[2]
            return Y[3]
        # Lower diagonal shaft tapering to foot (y=22..28)
        x_min, x_max = left_bolt_rows[y]
        if y == 22:
            x_min = 8
        if x == x_min + 1:
            return Y[4] if y <= 26 else Y[3]
        if x == x_max - 1:
            return Y[2] if y <= 25 else Y[1]
        return Y[3]

    render_region(img, left_bolt_mask, Y[0], shade_left_bolt, open_edges=left_open_top)

    # Right bolt: mirrored thick zigzag silhouette, lit consistently from top-left
    right_bolt_rows = {
        y: (31 - x2, 31 - x1) for y, (x1, x2) in left_bolt_rows.items()
    }
    right_bolt_mask = spans_to_mask(right_bolt_rows)
    right_open_top = {(x, 15) for x in range(19, 23)}

    def shade_right_bolt(x, y):
        if y == 16:
            return Y[2] if x <= 20 else Y[1]
        # Horizontal zig step at y=21: exposed inner-left shelf catches bright top-left light
        if y == 21:
            if x <= 22:
                return Y[5] if x <= 20 else Y[4]
            if x == 26:
                return Y[2]
            return Y[3]
        # Upper diagonal shaft slanting down-right (y=17..20)
        if y <= 20:
            x_min, x_max = right_bolt_rows[y]
            if x == x_max - 1 and y <= 19:
                return Y[4]  # upper-right bevel catches overhead light
            if x == x_min + 1:
                return Y[2]  # underside-left shaded
            return Y[3]
        # Lower diagonal shaft slanting down-right (y=22..28)
        x_min, x_max = right_bolt_rows[y]
        if y == 22:
            x_max = 23
        if x == x_min + 1 and y <= 24:
            return Y[4]
        if x == x_max - 1:
            return Y[1] if y >= 26 else Y[2]
        return Y[3] if y <= 26 else Y[2]

    render_region(img, right_bolt_mask, Y[0], shade_right_bolt, open_edges=right_open_top)

    # 3. Dark blue square seat in 3/4 top-down view (top plane y=2..11, front face y=12..15)
    seat_rows = {
        2: (6, 25),
        3: (5, 26),
        4: (4, 27),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (5, 26),
        15: (6, 25),
    }
    seat_mask = spans_to_mask(seat_rows)

    def shade_seat(x, y):
        # Top-left outer bevel highlight of the square seat top plane
        if y == 3:
            if 6 <= x <= 11:
                return N[5]
            return N[4] if x <= 22 else N[3]
        if 4 <= y <= 10:
            if x == 5:
                return N[5] if y <= 5 else N[4]
            if x == 26:
                return N[2]
            # Subtle square inset cushion tufting & top-left sheen
            if (x, y) in ((9, 5), (22, 5), (9, 9), (22, 9)):
                return N[1]
            if (x, y) in ((10, 6), (23, 6), (10, 10), (23, 10)):
                return N[4]
            if x + y <= 18:
                return N[4] if (x <= 10 and y == 4) else N[3]
            if x >= 22 and y >= 8:
                return N[2]
            return N[3]
        # Front horizontal bevel ridge separating top plane from front face
        if y == 11:
            if 5 <= x <= 9:
                return N[5]
            if x <= 20:
                return N[4]
            return N[3]
        # Front vertical face showing thickness and material depth (y=12..14)
        if y == 12:
            if x == 5:
                return N[3]
            return N[2] if x <= 17 else N[1]
        if y == 13:
            if x == 5:
                return N[2]
            return N[2] if x <= 12 else N[1]
        return N[1]

    render_region(img, seat_mask, N[0], shade_seat)

    return img


def draw_quill_feather_fire_screen():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    A = PAL["aka"]
    K = PAL["kuro"]
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["ink"][0]

    # 1. Soft opaque ground contact shadow under the heavy black iron shoe
    hline(img, 5, 26, 29, SH_OUT)
    hline(img, 7, 24, 29, SH_IN)
    hline(img, 6, 13, 30, SH_OUT)
    hline(img, 18, 25, 30, SH_OUT)
    hline(img, 14, 17, 30, PAL["pavement"][1])

    # 2. Back top rim of the heavy black iron shoe & socket trough (behind quills)
    hline(img, 10, 21, 19, K[0])
    hline(img, 9, 22, 20, K[0])
    hline(img, 10, 21, 20, K[2])
    hline(img, 7, 24, 21, K[0])
    hline(img, 8, 23, 21, K[3])

    # 3. Three broad copper feathers fanning upward with deep separating V-notches
    left_feather_rows = {
        4: (3, 7),
        5: (2, 8),
        6: (1, 8),
        7: (1, 8),
        8: (1, 9),
        9: (2, 9),
        10: (3, 10),  # crisp feather-barb nick on outer-left margin
        11: (3, 10),
        12: (3, 11),
        13: (4, 11),
        14: (5, 12),
        15: (6, 12),
        16: (7, 12),
        17: (8, 13),
        18: (9, 13),
        19: (10, 13),
        20: (10, 13),
        21: (11, 13),
    }
    left_mask = spans_to_mask(left_feather_rows)
    left_open_bottom = {(11, 22), (12, 22)}

    def shade_left_feather(x, y):
        # Diagonal raised central copper quill shaft from (5,6) to (12,20)
        shaft_x = 5 + round((y - 6) * 7.0 / 14.0)
        if y >= 6 and x == shaft_x:
            return A[6] if y <= 14 else A[5]
        if y >= 7 and x == shaft_x + 1 and y >= 10:
            return A[3] if y <= 15 else A[2]
        # Top-facing arched plume crown (3/4 top-down upper plane)
        if y <= 7:
            if x <= 5 and y <= 6:
                return A[7] if (x in (3, 4) and y == 5) else A[6]
            return A[5]
        if y == 8:
            return A[5] if x <= 5 else A[4]
        # Diagonal copper feather barbs across the broad vane
        if y >= 18:
            return A[2] if x <= 11 else A[1]
        barb = (x + y) % 2
        if x < shaft_x:
            if y <= 12:
                return A[5] if barb == 0 else A[4]
            return A[4] if barb == 0 else A[3]
        else:
            if y <= 13:
                return A[5] if barb == 0 else A[4]
            return A[3] if barb == 0 else A[2]

    render_region(img, left_mask, A[0], shade_left_feather, open_edges=left_open_bottom)

    right_feather_rows = {
        y: (31 - x2, 31 - x1) for y, (x1, x2) in left_feather_rows.items()
    }
    right_mask = spans_to_mask(right_feather_rows)
    right_open_bottom = {(19, 22), (20, 22)}

    def shade_right_feather(x, y):
        # Diagonal raised central copper quill shaft from (26,6) to (19,20)
        shaft_x = 26 - round((y - 6) * 7.0 / 14.0)
        if y >= 6 and x == shaft_x:
            return A[6] if y <= 12 else A[5]
        if y >= 7 and x == shaft_x + 1 and x <= 29:
            return A[2]
        # Top-facing arched plume crown catching top-left light
        if y <= 7:
            if x <= 26:
                return A[6] if y <= 6 else A[5]
            return A[5] if y == 5 else A[4]
        if y == 8:
            return A[4] if x <= 26 else A[3]
        if y >= 18:
            return A[2] if x <= 19 else A[1]
        barb = (x - y) % 2
        if x < shaft_x:
            if y <= 13:
                return A[5] if barb == 0 else A[4]
            return A[4] if barb == 0 else A[3]
        else:
            if y <= 12:
                return A[4] if barb == 0 else A[3]
            return A[3] if barb == 0 else A[2]

    render_region(img, right_mask, A[0], shade_right_feather, open_edges=right_open_bottom)

    # Center broad copper feather rising straight up (drawn slightly overlapping inner bases)
    center_feather_rows = {
        1: (14, 17),
        2: (12, 19),
        3: (11, 20),
        4: (11, 20),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
        8: (11, 19),  # subtle natural barb nick on right margin
        9: (11, 20),
        10: (12, 19),
        11: (12, 19),
        12: (12, 19),
        13: (12, 19),
        14: (13, 18),
        15: (13, 18),
        16: (13, 18),
        17: (13, 18),
        18: (14, 17),
        19: (14, 17),
        20: (14, 17),
        21: (14, 17),
    }
    center_mask = spans_to_mask(center_feather_rows)
    center_open_bottom = {(15, 22), (16, 22)}

    def shade_center_feather(x, y):
        # Top-facing arched plume crown (y=2..4)
        if y <= 4:
            if x <= 15:
                return A[7] if (x in (13, 14) and y in (2, 3)) else A[6]
            return A[6] if x <= 17 else A[5]
        # Central raised 3D copper quill shaft (rachis) at x=15..16
        if x == 15:
            return A[7] if y <= 7 else (A[6] if y <= 15 else A[5])
        if x == 16:
            return A[4] if y <= 6 else (A[3] if y <= 15 else A[2])
        # Subtle forward-arch contour transition at y=5
        if y == 5:
            return A[5] if x < 15 else A[4]
        if y >= 18:
            return A[2] if x < 15 else A[1]
        # Angled copper feather barbs on left and right vanes
        if x < 15:
            barb = (x + y) % 2
            if y <= 12:
                return A[6] if (barb == 0 and y <= 8) else (A[5] if barb == 0 else A[4])
            return A[4] if barb == 0 else A[3]
        else:
            barb = (y - x) % 2
            if y <= 12:
                return A[5] if barb == 0 else A[3]
            return A[3] if barb == 0 else A[2]

    render_region(img, center_mask, A[0], shade_center_feather, open_edges=center_open_bottom)

    # 4. Heavy black iron shoe front collar, broad 3/4 top deck, and splayed front feet (y=22..29)
    # Row 22: front clamping rim of the iron socket + wide side shoulders of the shoe deck
    put(img, 7, 22, K[0])
    put(img, 8, 22, K[4])
    put(img, 9, 22, K[0])
    hline(img, 10, 14, 22, K[5])
    hline(img, 11, 13, 22, K[6])
    hline(img, 15, 21, 22, K[4])
    put(img, 22, 22, K[0])
    put(img, 23, 22, K[3])
    put(img, 24, 22, K[0])

    # Rows 23..24: vertical riveted collar wall + broad 3/4 top plane wings of the shoe
    for y in (23, 24):
        put(img, 6, y, K[0])
        put(img, 7, y, K[5] if y == 23 else K[4])
        put(img, 8, y, K[4])
        put(img, 9, y, K[1])
        for x in range(10, 22):
            put(img, x, y, K[2] if x <= 16 else K[1])
        put(img, 22, y, K[0])
        put(img, 23, y, K[3])
        put(img, 24, y, K[3] if y == 23 else K[2])
        put(img, 25, y, K[0])

    # Three metallic iron rivets along the socket collar
    for rx in (11, 15, 20):
        put(img, rx, 23, K[6] if rx <= 15 else K[5])

    # Row 25: broad forward-projecting horizontal top deck of the heavy iron shoe
    put(img, 6, 25, K[0])
    hline(img, 7, 10, 25, K[5])
    hline(img, 11, 17, 25, K[4])
    hline(img, 18, 24, 25, K[3])
    put(img, 25, 25, K[0])

    # Row 26: crisp front bevel ridge between horizontal top deck and vertical front face
    put(img, 6, 26, K[0])
    hline(img, 7, 9, 26, K[6])
    hline(img, 10, 16, 26, K[5])
    hline(img, 17, 24, 26, K[4])
    put(img, 25, 26, K[0])

    # Row 27: heavy vertical cast-iron front face
    put(img, 6, 27, K[0])
    put(img, 7, 27, K[3])
    hline(img, 8, 15, 27, K[2])
    hline(img, 16, 24, 27, K[1])
    put(img, 25, 27, K[0])

    # Row 28: arched underside cutout separating the two heavy planted iron shoe feet
    put(img, 6, 28, K[0])
    put(img, 7, 28, K[2])
    hline(img, 8, 12, 28, K[1])
    hline(img, 13, 18, 28, K[0])
    hline(img, 19, 24, 28, K[1])
    put(img, 25, 28, K[0])

    # Row 29: bottom iron outlines of left and right shoe feet
    hline(img, 6, 12, 29, K[0])
    hline(img, 19, 25, 29, K[0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-magic-bean-pillow-bed": draw_magic_bean_pillow_bed(),
        "fa-lightning-leg-stool": draw_lightning_leg_stool(),
        "fa-quill-feather-fire-screen": draw_quill_feather_fire_screen(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()