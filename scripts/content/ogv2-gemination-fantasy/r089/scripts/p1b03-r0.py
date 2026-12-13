import math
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hspan(px, w, h, x1, x2, y, color):
    if 0 <= y < h:
        for x in range(max(0, x1), min(w - 1, x2) + 1):
            px[x, y] = color


def make_mask(w, h):
    return [[False] * w for _ in range(h)]


def mask_span(mask, x1, x2, y):
    h = len(mask)
    w = len(mask[0])
    if 0 <= y < h:
        for x in range(max(0, x1), min(w - 1, x2) + 1):
            mask[y][x] = True


def mask_ellipse(mask, cx, cy, rx, ry):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True


def apply_shaded_mask(px, w, h, mask, outline_color, shade_fn):
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_outline = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                px[x, y] = outline_color
            else:
                px[x, y] = shade_fn(x, y)


def draw_template(px, w, h, ox, oy, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                put(px, w, h, ox + dx, oy + dy, cmap[ch])


def draw_fig_jam_funnel():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Contact shadow beneath squat cream crock
    for y in range(26, 31):
        for x in range(4, 28):
            d2 = ((x - 15.5) / 10.6) ** 2 + ((y - 28.3) / 2.1) ** 2
            if d2 <= 1.0:
                put(px, w, h, x, y, C("pavement", 0) if d2 < 0.58 else C("pavement", 1))

    # 2. Squat cream crock lug handles (drawn just behind/at sides of belly)
    left_lug = [
        ".OO",
        "OHL",
        "OMD",
        ".OO",
    ]
    right_lug = [
        "OO.",
        "DMO",
        "ddO",
        "OO.",
    ]
    lug_map = {
        "O": C("cream", 0),
        "H": C("cream", 5),
        "L": C("cream", 4),
        "M": C("cream", 3),
        "D": C("cream", 2),
        "d": C("cream", 1),
    }
    draw_template(px, w, h, 3, 20, left_lug, lug_map)
    draw_template(px, w, h, 26, 20, right_lug, lug_map)

    # 3. Squat cream crock belly
    crock_mask = make_mask(w, h)
    crock_rows = {
        18: (9, 22),
        19: (7, 24),
        20: (6, 25),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (10, 21),
    }
    for y, (x1, x2) in crock_rows.items():
        mask_span(crock_mask, x1, x2, y)

    def crock_shade(x, y):
        nx = (x - 15.5) / 10.5
        ny = (y - 23.0) / 5.5
        val = nx * 0.72 + ny * 0.55
        if 8 <= x <= 11 and 19 <= y <= 21:
            idx = 6
        elif val < -0.32:
            idx = 5
        elif val < 0.08:
            idx = 4
        elif val < 0.42:
            idx = 3
        elif val < 0.72:
            idx = 2
        else:
            idx = 1

        # Curved potter's rib detail around belly
        rib_y = 23 if (x <= 9 or x >= 22) else 24
        if y == rib_y:
            idx = max(1, idx - 1)
        elif y == rib_y + 1:
            idx = min(6, idx + 1)
        return C("cream", idx)

    apply_shaded_mask(px, w, h, crock_mask, C("cream", 0), crock_shade)

    # 4. Squat crock open neck & thick rolled ceramic rim
    rim_mask = make_mask(w, h)
    mask_ellipse(rim_mask, 15.5, 16.5, 7.6, 2.6)

    def rim_shade(x, y):
        if x < 13:
            return C("cream", 6 if y >= 16 else 5)
        elif x < 18:
            return C("cream", 5 if y >= 17 else 4)
        elif x < 21:
            return C("cream", 3)
        return C("cream", 2)

    apply_shaded_mask(px, w, h, rim_mask, C("cream", 0), rim_shade)

    # Open neck cavity with dark fig jam pooling inside
    for y in range(15, 18):
        for x in range(10, 22):
            d2 = ((x - 15.5) / 5.5) ** 2 + ((y - 16.3) / 1.55) ** 2
            if d2 <= 1.0:
                if y == 15:
                    put(px, w, h, x, y, C("ink", 0))
                else:
                    jam_c = C("rooftile", 1) if x < 15 else C("maple", 0)
                    put(px, w, h, x, y, jam_c)
    put(px, w, h, 12, 16, C("pink", 1))
    put(px, w, h, 11, 16, C("pink", 3))
    # Tiny jam drip on front-left of crock collar
    put(px, w, h, 12, 18, C("maple", 1))
    put(px, w, h, 12, 19, C("pink", 1))

    # 5. Copper funnel side ring handle on upper right
    ring_rows = [
        "OO.",
        "HLO",
        ".MO",
        "DO.",
        "O..",
    ]
    copper_map = {
        "O": C("orange", 0),
        "d": C("orange", 1),
        "D": C("orange", 2),
        "M": C("orange", 3),
        "L": C("orange", 4),
        "H": C("orange", 5),
    }
    draw_template(px, w, h, 28, 4, ring_rows, copper_map)

    # 6. Wide copper funnel: broad triangular bowl tapering into crock's open neck
    funnel_mask = make_mask(w, h)
    cone_spans = {
        5: (3, 28),
        6: (4, 27),
        7: (5, 26),
        8: (6, 25),
        9: (7, 24),
        10: (9, 22),
        11: (10, 21),
        12: (11, 20),
        13: (12, 19),
        14: (13, 18),
        15: (14, 17),
        16: (14, 17),
    }
    for y, (x1, x2) in cone_spans.items():
        mask_span(funnel_mask, x1, x2, y)
    mask_ellipse(funnel_mask, 15.5, 5.0, 12.6, 3.35)

    def funnel_shade(x, y):
        x1, x2 = cone_spans.get(y, (4, 27))
        span = max(1.0, float(x2 - x1))
        u = (x - x1) / span
        # Rolled spout collar highlight at y == 14
        if y == 14:
            if u < 0.35:
                return C("orange", 5)
            elif u < 0.7:
                return C("orange", 3)
            return C("orange", 2)
        if u < 0.13:
            return C("orange", 2)
        elif u < 0.27:
            return C("orange", 5 if y <= 11 else 4)
        elif u < 0.48:
            return C("orange", 4)
        elif u < 0.70:
            return C("orange", 3)
        elif u < 0.88:
            return C("orange", 2)
        else:
            return C("orange", 1)

    apply_shaded_mask(px, w, h, funnel_mask, C("orange", 0), funnel_shade)

    # Re-sculpt the top elliptical copper rim & dark fig jam interior in 3/4 view
    for y in range(2, 9):
        for x in range(3, 29):
            od2 = ((x - 15.5) / 12.6) ** 2 + ((y - 5.0) / 3.35) ** 2
            if od2 > 1.0:
                continue
            # Keep 1px dark copper outer outline on top ellipse
            is_top_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nod2 = ((x + dx - 15.5) / 12.6) ** 2 + ((y + dy - 5.0) / 3.35) ** 2
                if nod2 > 1.0 and (y + dy <= 5 or (x + dx < cone_spans.get(y + dy, (99, -1))[0] or x + dx > cone_spans.get(y + dy, (99, -1))[1])):
                    is_top_edge = True
                    break
            if is_top_edge:
                put(px, w, h, x, y, C("orange", 0))
                continue

            id2 = ((x - 15.5) / 10.6) ** 2 + ((y - 5.05) / 2.35) ** 2
            if id2 > 1.0:
                # Rolled copper lip
                if x < 12:
                    put(px, w, h, x, y, C("orange", 5 if y >= 5 else 4))
                elif x < 20:
                    put(px, w, h, x, y, C("orange", 4 if y >= 6 else 3))
                elif x < 25:
                    put(px, w, h, x, y, C("orange", 3))
                else:
                    put(px, w, h, x, y, C("orange", 2))
            else:
                # Inside wide copper bowl: upper copper wall + thick dark fig jam pool
                jam_d2 = ((x - 15.5) / 10.2) ** 2 + ((y - 5.45) / 1.95) ** 2
                if y == 3 and jam_d2 > 0.92:
                    # Inner copper wall peeking above jam level
                    put(px, w, h, x, y, C("orange", 1) if x < 16 else C("orange", 3))
                else:
                    # Dark fig jam filling the bowl
                    center_swirl = ((x - 15.5) / 3.2) ** 2 + ((y - 5.8) / 1.1) ** 2
                    if jam_d2 > 0.84:
                        put(px, w, h, x, y, C("maple", 0))
                    elif center_swirl < 0.45:
                        put(px, w, h, x, y, C("ink", 0))
                    elif center_swirl < 1.0:
                        put(px, w, h, x, y, C("maple", 1))
                    elif x < 15:
                        put(px, w, h, x, y, C("pink", 1) if y <= 5 else C("rooftile", 1))
                    else:
                        put(px, w, h, x, y, C("rooftile", 1) if y <= 5 else C("maple", 1))

    # Glossy jam surface highlights & golden fig seeds
    for gx, gy, gc in [
        (8, 5, C("pink", 2)),
        (9, 5, C("pink", 4)),
        (10, 4, C("pink", 4)),
        (11, 4, C("pink", 3)),
        (12, 4, C("pink", 2)),
        (19, 5, C("pink", 2)),
        (20, 5, C("pink", 3)),
        (21, 5, C("pink", 2)),
        (14, 6, C("pink", 2)),
    ]:
        put(px, w, h, gx, gy, gc)

    # Fig seeds suspended in the dark jam
    for sx, sy in [(7, 5), (13, 5), (17, 4), (18, 6), (23, 5), (11, 6)]:
        put(px, w, h, sx, sy, C("cream", 4))

    return img


def draw_slipper_settee():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Contact shadow beneath heel-to-heel slippers
    for y in range(25, 30):
        for x in range(4, 44):
            dl = ((x - 14.5) / 10.0) ** 2 + ((y - 27.6) / 1.9) ** 2
            dr = ((x - 32.5) / 10.0) ** 2 + ((y - 27.6) / 1.9) ** 2
            dc = ((x - 23.5) / 6.5) ** 2 + ((y - 27.6) / 1.8) ** 2
            d2 = min(dl, dr, dc)
            if d2 <= 1.0:
                put(px, w, h, x, y, C("pavement", 0) if d2 < 0.58 else C("pavement", 1))

    # 2. Back heel-collars of the two slippers peeking behind cushion (heel-to-heel at x=23|24)
    back_left = make_mask(w, h)
    mask_span(back_left, 19, 23, 9)
    mask_span(back_left, 12, 23, 10)
    mask_span(back_left, 10, 23, 11)
    mask_span(back_left, 10, 23, 12)
    apply_shaded_mask(
        px,
        w,
        h,
        back_left,
        C("yellow", 0),
        lambda x, y: C("yellow", 4 if y == 10 else 2),
    )

    back_right = make_mask(w, h)
    mask_span(back_right, 24, 28, 9)
    mask_span(back_right, 24, 35, 10)
    mask_span(back_right, 24, 37, 11)
    mask_span(back_right, 24, 37, 12)
    apply_shaded_mask(
        px,
        w,
        h,
        back_right,
        C("yellow", 0),
        lambda x, y: C("yellow", 3 if y == 10 else 1),
    )
    # Single 1px seam between back heel rims
    put(px, w, h, 24, 10, C("yellow", 3))
    put(px, w, h, 24, 11, C("wood", 1))

    # 3. Long plush indigo cushion nestled across both slippers
    cush_mask = make_mask(w, h)
    for x in range(12, 36):
        # Subtle tufted pillow scallops along back top contour
        top_y = 11 if x in (16, 23, 24, 31) else 10
        for y in range(top_y, 22):
            cush_mask[y][x] = True
    for y in range(11, 21):
        mask_span(cush_mask, 10, 37, y)
    for y in range(12, 20):
        mask_span(cush_mask, 8, 39, y)

    def cushion_shade(x, y):
        # Top plane: y = 11..17, Front bolster face: y = 18..20
        if y <= 16:
            # Top plane of long indigo cushion
            if y <= 12 and x not in (16, 23, 24, 31) and x < 34:
                return C("navy", 5 if (x % 7 in (2, 3, 4) and x < 29) else 4)
            if y <= 14:
                return C("navy", 4 if x < 30 else 3)
            return C("navy", 3 if x < 32 else 2)
        elif y == 17:
            # Welted piping seam between top plane and front face
            if x in (16, 23, 24, 31):
                return C("navy", 2)
            return C("blue", 4) if x < 26 else C("navy", 4)
        else:
            # Shaded front face of bolster cushion
            if x in (16, 23, 24, 31):
                return C("navy", 1)
            if y == 18:
                return C("navy", 2 if x < 31 else 1)
            return C("navy", 1)

    apply_shaded_mask(px, w, h, cush_mask, C("navy", 0), cushion_shade)

    # 3 quilted button tufts across the cushion's broad top plane
    for tx in (16, 23, 31):
        put(px, w, h, tx - 1, 14, C("navy", 2))
        put(px, w, h, tx + 1, 14, C("navy", 1))
        put(px, w, h, tx, 13, C("navy", 2))
        put(px, w, h, tx, 15, C("navy", 1))
        put(px, w, h, tx - 1, 13, C("navy", 5))
        put(px, w, h, tx, 14, C("yellow", 4))
    put(px, w, h, 24, 14, C("yellow", 2))

    # 4. Dark leather soles & heel-to-heel stacked heel blocks
    sole_left = make_mask(w, h)
    mask_span(sole_left, 4, 7, 23)
    mask_span(sole_left, 5, 9, 24)
    mask_span(sole_left, 6, 18, 25)
    mask_span(sole_left, 8, 15, 26)
    mask_span(sole_left, 9, 15, 27)
    # Distinct stacked heel block on left slipper at x=19..23
    mask_span(sole_left, 19, 23, 25)
    mask_span(sole_left, 19, 23, 26)
    mask_span(sole_left, 19, 23, 27)

    sole_right = make_mask(w, h)
    for y in range(h):
        for x in range(w):
            if sole_left[y][x]:
                sole_right[y][47 - x] = True

    apply_shaded_mask(
        px,
        w,
        h,
        sole_left,
        C("darkwood", 0),
        lambda x, y: C("wood", 4 if x < 15 else 3),
    )
    apply_shaded_mask(
        px,
        w,
        h,
        sole_right,
        C("darkwood", 0),
        lambda x, y: C("wood", 3 if x < 31 else 2),
    )
    # Crisp 1px heel-block join highlight at x=24
    put(px, w, h, 24, 26, C("wood", 3))

    # 5. Two oversized ochre slippers (stiff curled toes at opposite ends, heels touching at 23|24)
    left_slipper = make_mask(w, h)
    left_spans = [
        (4, 6, 8),
        (5, 4, 9),
        (6, 3, 10),
        (7, 2, 6),
        (7, 8, 10),
        (8, 2, 6),
        (8, 9, 10),
        (9, 1, 7),
        (10, 1, 8),
        (11, 1, 10),
        (12, 1, 11),
        (13, 1, 12),
        (14, 2, 13),
        (15, 2, 13),
        (16, 2, 14),
        (17, 2, 14),
        (18, 3, 14),
        (19, 3, 14),
        (19, 21, 23),
        (20, 4, 15),
        (20, 20, 23),
        (21, 5, 23),
        (22, 6, 23),
        (23, 7, 23),
        (24, 8, 23),
        (25, 10, 23),
    ]
    for y, x1, x2 in left_spans:
        mask_span(left_slipper, x1, x2, y)

    right_slipper = make_mask(w, h)
    for y in range(h):
        for x in range(w):
            if left_slipper[y][x]:
                right_slipper[y][47 - x] = True

    def left_ochre_shade(x, y):
        # Top-left lighting on left curled toe & vamp
        if y <= 6:
            return C("yellow", 5 if x <= 7 else 4)
        if x <= 4 and y <= 15:
            return C("yellow", 5 if x <= 3 and y <= 12 else 4)
        if y <= 15 and x <= 10:
            return C("yellow", 4)
        if y >= 24:
            return C("yellow", 2)
        if x >= 12 and y <= 20:
            return C("yellow", 2)
        if x >= 20:
            return C("yellow", 3 if y <= 22 else 2)
        return C("yellow", 3)

    def right_ochre_shade(x, y):
        # Strict top-left lighting on right slipper (inner-left lit, outer-right shaded)
        if y <= 6:
            return C("yellow", 5 if x <= 40 else 3)
        if x <= 36 and y <= 17:
            return C("yellow", 4)
        if y <= 14 and x <= 41:
            return C("yellow", 4 if x <= 39 else 3)
        if x >= 43:
            return C("yellow", 1 if y >= 15 else 2)
        if y >= 24:
            return C("yellow", 1)
        if x <= 27:
            return C("yellow", 3 if (x <= 25 and y <= 22) else 2)
        return C("yellow", 2 if x >= 39 else 3)

    apply_shaded_mask(px, w, h, left_slipper, C("yellow", 0), left_ochre_shade)
    apply_shaded_mask(px, w, h, right_slipper, C("yellow", 0), right_ochre_shade)

    # Refine heel-to-heel center join so it is a crisp 1px seam with 3D bevel
    for y in range(20, 25):
        put(px, w, h, 23, y, C("yellow", 0))
        put(px, w, h, 24, y, C("yellow", 4 if y <= 22 else 3))

    # Decorative caravan gold embroidery ridges on both slipper vamps
    for ex, ey, ec in [
        (7, 13, C("yellow", 5)),
        (8, 14, C("orange", 3)),
        (9, 15, C("yellow", 5)),
        (10, 16, C("orange", 3)),
        (11, 17, C("yellow", 4)),
        (40, 13, C("yellow", 4)),
        (39, 14, C("orange", 3)),
        (38, 15, C("yellow", 4)),
        (37, 16, C("orange", 3)),
        (36, 17, C("yellow", 3)),
    ]:
        put(px, w, h, ex, ey, ec)

    return img


def draw_jar_drum_cart():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Contact shadows under wheels and drum cart base
    for y in range(22, 26):
        for x in range(2, 30):
            dl = ((x - 4.5) / 3.2) ** 2 + ((y - 23.0) / 1.2) ** 2
            dc = ((x - 15.0) / 8.5) ** 2 + ((y - 23.6) / 1.4) ** 2
            dr = ((x - 26.5) / 3.5) ** 2 + ((y - 24.0) / 1.2) ** 2
            d2 = min(dl, dc, dr)
            if d2 <= 1.0:
                put(px, w, h, x, y, C("soil", 0) if d2 < 0.65 else C("pavement", 1))

    # 2. Small desert sand drift where the short tow bar rests
    sand_mask = make_mask(w, h)
    sand_spans = {
        26: (8, 16),
        27: (6, 18),
        28: (5, 19),
        29: (6, 17),
        30: (8, 14),
    }
    for y, (x1, x2) in sand_spans.items():
        mask_span(sand_mask, x1, x2, y)

    def sand_shade(x, y):
        if y <= 27 and x <= 12:
            return C("cedar", 6)
        if y <= 28 and x <= 14:
            return C("cedar", 5)
        if y == 29 and x <= 12:
            return C("cedar", 4)
        return C("cedar", 3)

    apply_shaded_mask(px, w, h, sand_mask, C("cedar", 1), sand_shade)
    # Extra sand ripple grains
    put(px, w, h, 20, 26, C("cedar", 2))
    put(px, w, h, 21, 26, C("cedar", 4))

    # 3. Left dark wooden wheel (with protruding outer hub at x=1..3, y=14..17)
    wheel_cmap = {
        "O": C("darkwood", 0),
        "d": C("darkwood", 1),
        "g": C("darkwood", 1),
        "D": C("darkwood", 2),
        "M": C("darkwood", 3),
        "L": C("darkwood", 4),
        "H": C("darkwood", 5),
        "S": C("darkwood", 4),
    }
    left_wheel_rows = [
        "...OOO.",
        "..OHLMO",
        ".OLLOMO",
        ".OLgSgO",
        ".OLSgSO",
        ".OMgSgO",
        "OOOOgMO",
        "OHLOSMO",
        "OMDOSDO",
        "OOOOgDO",
        ".OMgSgO",
        ".ODSgSO",
        ".ODgSgO",
        ".ODDOdO",
        "..ODdO.",
        "...OOO.",
    ]
    draw_template(px, w, h, 1, 8, left_wheel_rows, wheel_cmap)

    # 4. Darkwood axle beam & lower pot cradle sitting between the wheels
    for y in range(18, 23):
        hspan(px, w, h, 6, 24, y, C("darkwood", 0))
    hspan(px, w, h, 7, 23, 19, C("darkwood", 3))
    hspan(px, w, h, 7, 23, 20, C("darkwood", 2))
    hspan(px, w, h, 9, 21, 21, C("darkwood", 3))

    # 5. Belly-shaped ochre pot drum body (nestled between left and right wheels)
    pot_mask = make_mask(w, h)
    pot_spans = {
        7: (8, 22),
        8: (8, 22),
        9: (8, 22),
        10: (7, 23),
        11: (6, 24),
        12: (6, 24),
        13: (6, 24),
        14: (6, 24),
        15: (6, 24),
        16: (6, 24),
        17: (7, 23),
        18: (7, 23),
        19: (8, 22),
        20: (10, 20),
        21: (12, 18),
    }
    for y, (x1, x2) in pot_spans.items():
        mask_span(pot_mask, x1, x2, y)

    def pot_shade(x, y):
        nx = (x - 15.0) / 9.0
        ny = (y - 14.5) / 7.0
        val = nx * 0.72 + ny * 0.50

        # Curved geometric desert band painted around the wide belly
        band_y = 15 if (x <= 9 or x >= 21) else 16
        if y == band_y and (x % 2 == 0):
            return C("orange", 2 if x < 16 else 1)

        if 9 <= x <= 11 and 12 <= y <= 13:
            return C("yellow", 5)
        if val < -0.28:
            return C("yellow", 4)
        if val < 0.14:
            return C("yellow", 3)
        if val < 0.45:
            return C("orange", 3)
        if val < 0.72:
            return C("yellow", 2)
        return C("yellow", 1)

    apply_shaded_mask(px, w, h, pot_mask, C("yellow", 0), pot_shade)

    # 6. Broad cream hide stretched across top of pot drum (y=2..10, ~45% top plane)
    hide_mask = make_mask(w, h)
    mask_ellipse(hide_mask, 15.0, 6.0, 8.3, 4.0)
    # Overhanging scalloped hide skirt gripping rim
    mask_span(hide_mask, 8, 22, 9)
    mask_span(hide_mask, 8, 22, 10)
    for sx in (9, 12, 15, 18, 21):
        mask_span(hide_mask, sx, sx + 1, 11)

    def hide_shade(x, y):
        if y >= 10:
            # Vertical overhang skirt of stretched hide
            return C("cream", 4 if x < 14 else (3 if x < 19 else 2))
        d_edge = ((x - 15.0) / 7.2) ** 2 + ((y - 5.8) / 3.1) ** 2
        if x < 16 and y <= 6 and d_edge < 0.65:
            return C("cream", 6)
        if d_edge < 0.78:
            return C("cream", 5 if x < 19 else 4)
        return C("cream", 4 if x < 16 else 3)

    apply_shaded_mask(px, w, h, hide_mask, C("cream", 0), hide_shade)

    # Rawhide V-tension lacing tying the cream hide down onto the ochre shoulder
    for lx in (9, 12, 15, 18, 21):
        put(px, w, h, lx, 11, C("cream", 3 if lx < 18 else 2))
        put(px, w, h, lx, 12, C("wood", 2))
        put(px, w, h, lx + 1, 12, C("wood", 3))
    hspan(px, w, h, 8, 22, 11, C("cream", 0))
    for lx in (9, 12, 15, 18, 21):
        put(px, w, h, lx, 11, C("cream", 4 if lx < 16 else 3))

    # 7. Right dark wooden wheel in 3/4 perspective (overlapping lower right edge of pot)
    right_wheel_rows = [
        "..OOO...",
        ".OLLMO..",
        "OLMOODO.",
        "OLgSgDO.",
        "OMSgSDO.",
        "OMgSgDO.",
        "OMgOOOO.",
        "OMSOHHLO",
        "ODSOMMDO",
        "ODgOOOO.",
        "ODgSgdO.",
        "ODSgSdO.",
        "ODgSgdO.",
        "ODDOOdO.",
        ".ODDdO..",
        "..OOO...",
    ]
    draw_template(px, w, h, 23, 9, right_wheel_rows, wheel_cmap)

    # 8. Short darkwood tow bar extending from front axle bracket down into the sand
    # Metal hitch bracket on front cradle
    hspan(px, w, h, 13, 17, 21, C("steel", 1))
    put(px, w, h, 14, 21, C("steel", 4))
    put(px, w, h, 16, 21, C("steel", 3))

    # Contact shadow directly beneath angled tow bar on the sand
    for bx, by in [(13, 25), (12, 26), (11, 27), (10, 28), (9, 29), (11, 29), (12, 29)]:
        put(px, w, h, bx, by, C("soil", 0))

    tow_mask = make_mask(w, h)
    tow_spans = [
        (22, 13, 16),
        (23, 12, 15),
        (24, 11, 14),
        (25, 10, 13),
        (26, 9, 12),
        (27, 7, 11),
        (28, 8, 12),
        (29, 10, 12),
    ]
    for y, x1, x2 in tow_spans:
        mask_span(tow_mask, x1, x2, y)

    def tow_shade(x, y):
        # Lit upper-left timber edge
        if (x + y) <= 36:
            return C("darkwood", 5)
        return C("darkwood", 3)

    apply_shaded_mask(px, w, h, tow_mask, C("darkwood", 0), tow_shade)
    # Highlight along top spine of tow bar & cross-pin, plus sand lapping over resting tip
    for hx, hy in [(14, 22), (13, 23), (12, 24), (11, 25), (10, 26), (8, 27), (9, 28), (11, 28)]:
        put(px, w, h, hx, hy, C("darkwood", 5))
    put(px, w, h, 8, 28, C("cedar", 6))
    put(px, w, h, 12, 29, C("cedar", 5))

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at pixel index {idx}"
            )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-fig-jam-funnel", (32, 32), draw_fig_jam_funnel()),
        ("fa-caravan-slipper-settee", (48, 32), draw_slipper_settee()),
        ("fa-desert-ochre-jar-drum-cart", (32, 32), draw_jar_drum_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()