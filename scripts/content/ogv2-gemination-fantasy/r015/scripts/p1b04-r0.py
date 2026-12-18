import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


def quad_bezier_y_by_x(p0, p1, p2):
    x0, y0 = p0
    x1, y1 = p1
    x2, y2 = p2
    buckets = {}
    steps = 400
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * x0 + 2.0 * mt * t * x1 + t * t * x2
        by = mt * mt * y0 + 2.0 * mt * t * y1 + t * t * y2
        ix = int(round(bx))
        buckets.setdefault(ix, []).append(by)
    res = {}
    lo, hi = min(x0, x2), max(x0, x2)
    last_y = y0 if x0 <= x2 else y2
    for x in range(lo, hi + 1):
        if x in buckets:
            vals = buckets[x]
            last_y = int(round(sum(vals) / len(vals)))
        res[x] = last_y
    res[x0] = y0
    res[x2] = y2
    return res


def quad_bezier_x_by_y(p0, p1, p2):
    x0, y0 = p0
    x1, y1 = p1
    x2, y2 = p2
    buckets = {}
    steps = 400
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * x0 + 2.0 * mt * t * x1 + t * t * x2
        by = mt * mt * y0 + 2.0 * mt * t * y1 + t * t * y2
        iy = int(round(by))
        buckets.setdefault(iy, []).append(bx)
    res = {}
    lo, hi = min(y0, y2), max(y0, y2)
    last_x = x0 if y0 <= y2 else x2
    for y in range(lo, hi + 1):
        if y in buckets:
            vals = buckets[y]
            last_x = int(round(sum(vals) / len(vals)))
        res[y] = last_x
    res[y0] = x0
    res[y2] = x2
    return res


def set_px(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def draw_stoneware_crucibles():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Material ramps (strictly 5 shades per main material + 2 shades for contact shadow)
    # Stoneware clay rims & interior walls (stone[0, 1, 2, 4, 5])
    CLAY_OUT = hex_to_rgba(PALETTE["stone"][0])
    CLAY_DRK = hex_to_rgba(PALETTE["stone"][1])
    CLAY_MID = hex_to_rgba(PALETTE["stone"][2])
    CLAY_LIT = hex_to_rgba(PALETTE["stone"][4])
    CLAY_HI = hex_to_rgba(PALETTE["stone"][5])

    # Soot-black fronts (kuro[0..4])
    SOOT_OUT = hex_to_rgba(PALETTE["kuro"][0])
    SOOT_DRK = hex_to_rgba(PALETTE["kuro"][1])
    SOOT_MID = hex_to_rgba(PALETTE["kuro"][2])
    SOOT_LIT = hex_to_rgba(PALETTE["kuro"][3])
    SOOT_HI = hex_to_rgba(PALETTE["kuro"][4])

    # Turquoise glaze streak (teal[0, 2, 3, 4, 5])
    GLZ_OUT = hex_to_rgba(PALETTE["teal"][0])
    GLZ_DRK = hex_to_rgba(PALETTE["teal"][2])
    GLZ_MID = hex_to_rgba(PALETTE["teal"][3])
    GLZ_LIT = hex_to_rgba(PALETTE["teal"][4])
    GLZ_HI = hex_to_rgba(PALETTE["teal"][5])

    # Soft contact shadow (asphalt[0, 1])
    SHD_CORE = hex_to_rgba(PALETTE["asphalt"][0])
    SHD_SOFT = hex_to_rgba(PALETTE["asphalt"][1])

    # 0. Contact shadow under bottom base (top-left light -> slightly offset down-right)
    for x in range(8, 25):
        set_px(px, x, 28, SHD_SOFT if x in (8, 24) else SHD_CORE)
    for x in range(9, 25):
        set_px(px, x, 29, SHD_SOFT if x in (9, 23, 24) else SHD_CORE)
    for x in range(11, 23):
        set_px(px, x, 30, SHD_SOFT if x in (11, 12, 20, 21, 22) else SHD_CORE)

    # =========================================================================
    # CRUCIBLE 1 (Bottom / Largest): Beaks at (2, 16), (11, 22), (29, 18)
    # =========================================================================
    c1_back = quad_bezier_y_by_x((2, 16), (16, 12), (29, 18))
    c1_fl = quad_bezier_y_by_x((2, 16), (6, 20), (11, 22))
    c1_fr = quad_bezier_y_by_x((11, 22), (21, 22), (29, 18))
    c1_front = {}
    c1_front.update(c1_fl)
    c1_front.update(c1_fr)

    c1_left_wall = quad_bezier_x_by_y((2, 16), (5, 22), (9, 28))
    c1_right_wall = quad_bezier_x_by_y((29, 18), (26, 23), (22, 28))
    c1_base = quad_bezier_y_by_x((9, 28), (15, 30), (22, 28))
    c1_ridge = quad_bezier_x_by_y((11, 22), (12, 26), (13, 29))

    # 1a. Crucible 1 back rim & hollow cavity (visible inside left & right beaks)
    for x in range(2, 30):
        yb = c1_back[x]
        yf = c1_front[x]
        for y in range(yb, yf + 1):
            if y == yb:
                set_px(px, x, y, CLAY_OUT)
            elif y == yb + 1:
                set_px(px, x, y, CLAY_LIT if x < 16 else CLAY_MID)
            else:
                # Top-left light illuminates inner right beak wall
                if x >= 25 and y <= yf - 1:
                    set_px(px, x, y, CLAY_MID if x >= 27 else CLAY_DRK)
                elif x <= 5 and y == yb + 2:
                    set_px(px, x, y, CLAY_DRK)
                else:
                    set_px(px, x, y, SOOT_OUT)

    # 1b. Crucible 1 tapered soot-black exterior front body
    for y in range(16, 30):
        xl = c1_left_wall.get(y, 9)
        xr = c1_right_wall.get(y, 22)
        rx = c1_ridge.get(y, 12)
        for x in range(xl, xr + 1):
            yf = c1_front.get(x, 22)
            ybot = c1_base.get(x, 28) if 9 <= x <= 22 else 28
            if y < yf or y > ybot:
                continue
            if x == xl or x == xr or y == ybot:
                set_px(px, x, y, SOOT_OUT)
            else:
                # Shaded facets meeting at front-left beak ridge rx
                if y == yf + 1:
                    col = SOOT_MID if x <= rx else SOOT_DRK
                elif x <= rx:
                    if x >= rx - 2 and y <= ybot - 2:
                        col = SOOT_HI if (x == rx - 1 and y in (24, 25, 26)) else SOOT_LIT
                    elif x <= xl + 2:
                        col = SOOT_MID
                    elif y >= ybot - 1:
                        col = SOOT_DRK
                    else:
                        col = SOOT_LIT
                else:
                    if x <= rx + 2 and y <= ybot - 2:
                        col = SOOT_MID
                    elif x >= xr - 2 or y >= ybot - 1:
                        col = SOOT_OUT if (x == xr - 1 and y >= 23) else SOOT_DRK
                    else:
                        col = SOOT_DRK
                # Subtle rough stoneware texture pits
                if (x, y) in ((7, 25), (10, 27), (16, 27), (20, 26)):
                    col = SOOT_MID if x <= rx else SOOT_OUT
                set_px(px, x, y, col)

    # 1c. Turquoise glaze streak across Crucible 1's soot-black front
    c1_glaze_spans = {
        4: (21, 21),
        5: (21, 22),
        6: (21, 23),
        7: (22, 24),
        8: (22, 24),
        9: (23, 25),
        10: (23, 25),
        11: (24, 26),
        12: (24, 27),  # Glossy glaze drip down central beak ridge
        13: (24, 26),
        14: (23, 25),
        15: (23, 25),
        16: (23, 25),
        17: (23, 24),
        18: (22, 24),
        19: (22, 24),
        20: (22, 23),
        21: (22, 23),
        22: (21, 23),
        23: (21, 22),
        24: (21, 22),
        25: (21, 21),
    }
    for x, (gy0, gy1) in c1_glaze_spans.items():
        yf = c1_front.get(x, 22)
        ybot = c1_base.get(x, 28) if 9 <= x <= 22 else 28
        for y in range(gy0, gy1 + 1):
            xl = c1_left_wall.get(y, 9)
            xr = c1_right_wall.get(y, 22)
            if x < xl or x > xr or y <= yf or y >= ybot:
                continue
            rx = c1_ridge.get(y, 12)
            if x == xl or x == xr:
                set_px(px, x, y, GLZ_OUT)
            elif (x, y) in ((7, 22), (8, 22), (10, 23), (11, 24), (12, 24)):
                set_px(px, x, y, GLZ_HI)
            elif x <= rx + 1:
                if y == gy1 and y > gy0:
                    set_px(px, x, y, GLZ_MID if x <= rx else GLZ_DRK)
                else:
                    set_px(px, x, y, GLZ_LIT)
            elif x <= 18:
                set_px(px, x, y, GLZ_DRK if y == gy1 else GLZ_MID)
            else:
                set_px(px, x, y, GLZ_OUT if (x >= 23 and y == gy1) else GLZ_DRK)

    # =========================================================================
    # CRUCIBLE 2 (Middle): Staggered beaks at (4, 10), (21, 15), (27, 9)
    # =========================================================================
    c2_back = quad_bezier_y_by_x((4, 10), (15, 6), (27, 9))
    c2_fl = quad_bezier_y_by_x((4, 10), (12, 14), (21, 15))
    c2_fr = quad_bezier_y_by_x((21, 15), (24, 13), (27, 9))
    c2_front = {}
    c2_front.update(c2_fl)
    c2_front.update(c2_fr)

    c2_left_wall = quad_bezier_x_by_y((4, 10), (5, 15), (7, 21))
    c2_right_wall = quad_bezier_x_by_y((27, 9), (26, 14), (23, 20))
    c2_ridge = quad_bezier_x_by_y((21, 15), (20, 18), (19, 21))

    # 2a. Crucible 2 back rim & hollow cavity
    for x in range(4, 28):
        yb = c2_back[x]
        yf = c2_front[x]
        for y in range(yb, yf + 1):
            if y == yb:
                set_px(px, x, y, CLAY_OUT)
            elif y == yb + 1:
                set_px(px, x, y, CLAY_HI if x < 14 else CLAY_LIT)
            else:
                if x >= 24 and y <= yf - 1:
                    set_px(px, x, y, CLAY_LIT if x == 26 else CLAY_MID)
                elif x <= 7 and y == yb + 2:
                    set_px(px, x, y, CLAY_DRK)
                else:
                    set_px(px, x, y, SOOT_OUT)

    # 2b. Crucible 2 soot-black exterior front body (nested inside Crucible 1's front rim)
    for y in range(10, 22):
        xl = c2_left_wall.get(y, 7)
        xr = c2_right_wall.get(y, 23)
        rx = c2_ridge.get(y, 20)
        for x in range(xl, xr + 1):
            yf = c2_front.get(x, 15)
            yc1 = c1_front.get(x, 21)
            if y < yf or y >= yc1:
                continue
            if x == xl or x == xr:
                set_px(px, x, y, SOOT_OUT)
            elif y == yc1 - 1:
                # Deep occlusion shadow right behind Crucible 1's front lip
                set_px(px, x, y, SOOT_DRK if x <= 14 else SOOT_OUT)
            else:
                if x <= rx:
                    if x in (11, 12, 13, 18, 19) and y >= yf + 2:
                        col = SOOT_HI if x in (12, 19) and y == yf + 2 else SOOT_LIT
                    elif x <= xl + 1:
                        col = SOOT_MID
                    else:
                        col = SOOT_LIT if x <= 16 else SOOT_MID
                else:
                    col = SOOT_DRK if x < xr - 1 else SOOT_OUT
                if (x, y) in ((9, 17), (16, 19)):
                    col = SOOT_MID
                set_px(px, x, y, col)

    # 2c. Turquoise glaze streak across Crucible 2's soot-black front
    c2_glaze_spans = {
        7: (14, 15),
        8: (14, 16),
        9: (15, 16),
        10: (15, 17),
        11: (16, 18),
        12: (16, 18),
        13: (16, 19),  # Thick glaze bead
        14: (17, 19),
        15: (17, 19),
        16: (17, 19),
        17: (17, 19),
        18: (17, 18),
        19: (17, 18),
        20: (17, 18),
        21: (17, 18),
        22: (16, 17),
    }
    for x, (gy0, gy1) in c2_glaze_spans.items():
        yf = c2_front.get(x, 15)
        yc1 = c1_front.get(x, 21)
        for y in range(gy0, gy1 + 1):
            xl = c2_left_wall.get(y, 7)
            xr = c2_right_wall.get(y, 23)
            if x <= xl or x >= xr or y <= yf + 1 or y >= yc1 - 1:
                continue
            if (x, y) in ((10, 15), (11, 16), (13, 17)):
                set_px(px, x, y, GLZ_HI)
            elif x <= 15:
                set_px(px, x, y, GLZ_MID if y == gy1 else GLZ_LIT)
            elif x <= 19:
                set_px(px, x, y, GLZ_DRK if y == gy1 else GLZ_MID)
            else:
                set_px(px, x, y, GLZ_DRK)

    # 2d. Crucible 1 front rim lip & staggered pouring beaks overlapping Crucible 2
    for x in range(2, 30):
        yf = c1_front[x]
        if x in (2, 29):
            set_px(px, x, yf, CLAY_OUT)
            set_px(px, x, yf + 1, CLAY_OUT)
        elif x == 3:
            # Left pouring beak groove
            set_px(px, x, yf - 1, CLAY_OUT)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_DRK)
        elif x == 28:
            # Right pouring beak groove
            set_px(px, x, yf - 1, CLAY_OUT)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_DRK)
        elif x == 11:
            # Pinched front-left pouring beak pocket & channel
            set_px(px, 10, yf - 1, SOOT_OUT)
            set_px(px, 11, yf - 1, SOOT_OUT)
            set_px(px, 12, yf - 1, SOOT_OUT)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_LIT)
            set_px(px, x, yf + 2, CLAY_DRK)
        else:
            top_col = CLAY_HI if x < 11 else (CLAY_LIT if x < 21 else CLAY_MID)
            und_col = CLAY_MID if x < 13 else CLAY_DRK
            set_px(px, x, yf, top_col)
            set_px(px, x, yf + 1, und_col)
            if x in (4, 5) or x in (26, 27):
                set_px(px, x, yf + 1, CLAY_OUT if x in (4, 27) else und_col)

    # =========================================================================
    # CRUCIBLE 3 (Top / Smallest): Staggered beaks at (7, 2), (14, 9), (24, 3)
    # =========================================================================
    c3_back = quad_bezier_y_by_x((7, 2), (15, 0), (24, 3))
    c3_fl = quad_bezier_y_by_x((7, 2), (10, 6), (14, 9))
    c3_fr = quad_bezier_y_by_x((14, 9), (19, 7), (24, 3))
    c3_front = {}
    c3_front.update(c3_fl)
    c3_front.update(c3_fr)

    c3_left_wall = quad_bezier_x_by_y((7, 2), (8, 8), (9, 15))
    c3_right_wall = quad_bezier_x_by_y((24, 3), (23, 9), (21, 15))

    # 3a. Crucible 3 open triangular top mouth & concave stoneware interior
    for x in range(7, 25):
        yb = c3_back[x]
        yf = c3_front[x]
        for y in range(yb, yf + 1):
            if y == yb:
                set_px(px, x, y, CLAY_OUT)
            elif y == yb + 1:
                if x in (7, 24):
                    set_px(px, x, y, CLAY_OUT)
                elif x == 8 or x == 23:
                    # Recessed pouring channels at top-left & top-right beaks
                    set_px(px, x, y, CLAY_MID)
                else:
                    set_px(px, x, y, CLAY_HI if x <= 16 else CLAY_LIT)
            else:
                # Concave 3/4 interior bowl: left wall shaded, back-right wall lit by top-left light
                depth = y - (yb + 1)
                if x <= 12:
                    col = CLAY_OUT if (depth == 1 and x >= 10) else SOOT_OUT
                elif x <= 15:
                    if depth == 1:
                        col = CLAY_DRK
                    elif y >= yf - 1 and x == 14:
                        col = CLAY_DRK
                    else:
                        col = SOOT_OUT
                else:
                    if depth == 1:
                        col = CLAY_LIT if x >= 18 else CLAY_MID
                    elif depth == 2:
                        col = CLAY_MID if x >= 17 else CLAY_DRK
                    elif depth == 3:
                        col = CLAY_DRK
                    else:
                        col = SOOT_OUT
                set_px(px, x, y, col)

    # 3b. Crucible 3 soot-black exterior front body (nested inside Crucible 2)
    for y in range(3, 16):
        xl = c3_left_wall.get(y, 9)
        xr = c3_right_wall.get(y, 21)
        rx = 14
        for x in range(xl, xr + 1):
            yf = c3_front.get(x, 9)
            yc2 = c2_front.get(x, 14)
            if y < yf or y >= yc2:
                continue
            if x == xl or x == xr:
                set_px(px, x, y, SOOT_OUT)
            elif y == yc2 - 1:
                set_px(px, x, y, SOOT_DRK if x <= rx else SOOT_OUT)
            else:
                if x <= rx:
                    if x in (12, 13, 14) and y <= yc2 - 2:
                        col = SOOT_HI if (x == 13 and y == yf + 2) else SOOT_LIT
                    elif x == xl + 1:
                        col = SOOT_MID
                    else:
                        col = SOOT_LIT
                else:
                    if x in (15, 16):
                        col = SOOT_MID
                    elif x >= xr - 1:
                        col = SOOT_OUT
                    else:
                        col = SOOT_DRK
                set_px(px, x, y, col)

    # 3c. Turquoise glaze streak across Crucible 3's soot-black front
    c3_glaze_spans = {
        9: (8, 9),
        10: (8, 10),
        11: (9, 11),
        12: (10, 12),
        13: (10, 12),
        14: (11, 12),
        15: (11, 12),
        16: (10, 12),
        17: (10, 11),
        18: (10, 11),
        19: (9, 11),
        20: (9, 10),
    }
    for x, (gy0, gy1) in c3_glaze_spans.items():
        yf = c3_front.get(x, 9)
        yc2 = c2_front.get(x, 14)
        for y in range(gy0, gy1 + 1):
            xl = c3_left_wall.get(y, 9)
            xr = c3_right_wall.get(y, 21)
            if x <= xl or x >= xr or y <= yf + 1 or y >= yc2 - 1:
                continue
            if (x, y) in ((11, 9), (12, 10)):
                set_px(px, x, y, GLZ_HI)
            elif x <= 14:
                set_px(px, x, y, GLZ_MID if y == gy1 else GLZ_LIT)
            elif x <= 17:
                set_px(px, x, y, GLZ_DRK if y == gy1 else GLZ_MID)
            else:
                set_px(px, x, y, GLZ_DRK)

    # 3d. Crucible 2 front rim lip & staggered pouring beaks overlapping Crucible 3
    for x in range(4, 28):
        yf = c2_front[x]
        if x in (4, 27):
            set_px(px, x, yf, CLAY_OUT)
            set_px(px, x, yf + 1, CLAY_OUT)
        elif x == 5:
            set_px(px, x, yf - 1, CLAY_OUT)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_DRK)
        elif x == 26:
            set_px(px, x, yf - 1, CLAY_OUT)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_DRK)
        elif x == 21:
            # Pinched front-right pouring beak pocket & channel
            set_px(px, 20, yf - 1, SOOT_OUT)
            set_px(px, 21, yf - 1, SOOT_OUT)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_DRK)
        else:
            top_col = CLAY_HI if x < 14 else (CLAY_LIT if x < 22 else CLAY_MID)
            und_col = CLAY_MID if x < 16 else CLAY_DRK
            set_px(px, x, yf, top_col)
            set_px(px, x, yf + 1, und_col)

    # 3e. Crucible 3 front rim lip & staggered pouring beaks
    for x in range(7, 25):
        yf = c3_front[x]
        if x in (7, 24):
            set_px(px, x, yf, CLAY_OUT)
            set_px(px, x, yf + 1, CLAY_OUT)
        elif x == 8:
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_OUT)
        elif x == 23:
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_OUT)
        elif x == 14:
            # Pinched front-center pouring spout groove
            set_px(px, x, yf - 1, CLAY_DRK)
            set_px(px, x, yf, CLAY_MID)
            set_px(px, x, yf + 1, CLAY_DRK)
        else:
            top_col = CLAY_HI if x < 14 else CLAY_LIT
            und_col = CLAY_MID if x < 15 else CLAY_DRK
            set_px(px, x, yf, top_col)
            set_px(px, x, yf + 1, und_col)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgbs = set()
    for shades in PALETTE.values():
        for h in shades:
            allowed_rgbs.add(hex_to_rgb(h))

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Pixel RGB {(r, g, b)} at ({x}, {y}) is not in palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stoneware-crucibles": ((32, 32), draw_stoneware_crucibles),
    }

    for sprite_id, (expected_size, builder) in sprites.items():
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()