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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGBS = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def fill_ellipse_px(img, cx, cy, rx, ry, rgba):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), rgba)


def outline_mask_4(img, mask, outline_rgba):
    w, h = img.size
    for (x, y) in mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in mask:
                img.putpixel((nx, ny), outline_rgba)


def draw_broad_leaf(img, p0, p1, p2, w_max):
    w, h = img.size
    samples = []
    steps = 120
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-6, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen
        if t < 0.10:
            rad = 0.75 + (w_max * 0.25) * (t / 0.10)
        else:
            u = (t - 0.10) / 0.90
            rad = w_max * math.sin(math.pi * (u ** 0.72))
        samples.append((t, bx, by, tx, ty, rad))

    interior = {}
    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_s = None
            for s in samples:
                d = math.hypot(x - s[1], y - s[2])
                if d <= s[5] and d < best_d:
                    best_d = d
                    best_s = s
            if best_s is not None:
                interior[(x, y)] = (best_d, best_s)

    tip_px = (int(round(p2[0])), int(round(p2[1])))
    if 0 <= tip_px[0] < w and 0 <= tip_px[1] < h:
        interior[tip_px] = (0.0, samples[-1])

    mask = set(interior.keys())
    for (x, y), (dist, s) in interior.items():
        t, bx, by, tx, ty, rad = s
        # Compute position relative to spine and top-left lighting (-0.7, -0.7)
        vx = x - bx
        vy = y - by
        light_dot = -(vx * 0.72 + vy * 0.72)
        if 0.14 < t < 0.88 and dist < 0.68:
            shade = 6 if (0.28 < t < 0.72) else 5
        elif t < 0.18:
            shade = 2 if light_dot >= 0 else 1
        else:
            if light_dot > 1.1:
                shade = 6 if (0.30 < t < 0.65) else 5
            elif light_dot > 0.15:
                shade = 5 if (0.25 < t < 0.75) else 4
            elif light_dot > -0.65:
                shade = 4 if t > 0.35 else 3
            elif light_dot > -1.45:
                shade = 3
            else:
                shade = 2
        put_px(img, x, y, col("foliage", shade))

    outline_mask_4(img, mask, col("foliage", 0))


def build_iron_kettle_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Grounded soft contact shadow
    fill_ellipse_px(img, 15.5, 28.2, 9.6, 2.2, col("pavement", 1))
    fill_ellipse_px(img, 15.5, 28.2, 7.2, 1.4, col("pavement", 0))
    for sx in (4, 5, 25, 26):
        put_px(img, sx, 28, col("pavement", 1))

    # 2. Squat cast-iron kettle body spans
    row_spans = {
        12: (10, 20),
        13: (8, 22),
        14: (8, 22),
        15: (8, 22),
        16: (8, 22),
        17: (7, 23),
        18: (6, 24),
        19: (6, 24),
        20: (6, 24),
        21: (6, 24),
        22: (6, 24),
        23: (6, 24),
        24: (6, 24),
        25: (7, 23),
        26: (8, 22),
        27: (10, 20),
    }
    body_mask = set()
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            body_mask.add((x, y))
    # Squat dwarven iron feet nubs
    for fx in (9, 10, 11, 19, 20, 21):
        body_mask.add((fx, 27))
        body_mask.add((fx, 28))

    for (x, y) in body_mask:
        is_edge = any(
            (nx, ny) not in body_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, col("kuro", 0))
            continue

        # Belly shading (top-left light)
        if y == 17:
            shade = 2 if x <= 12 else (1 if x <= 18 else 0)
        elif y >= 26:
            shade = 2 if x <= 11 else 1
        else:
            if x <= 9:
                shade = 3
            elif x <= 12:
                shade = 4 if y <= 21 else 3
            elif x <= 16:
                shade = 3 if y <= 20 else 2
            elif x <= 20:
                shade = 2 if y <= 21 else 1
            else:
                shade = 1

        # Dwarven forged belly band curving slightly in 3/4 view
        band_y = 22 if (11 <= x <= 19) else 21
        if y == band_y:
            shade = min(5, shade + 1)
        elif y == band_y + 1:
            shade = max(1, shade - 1)

        put_px(img, x, y, col("kuro", shade))

    # Specular sheen on top-left shoulder & dwarven band rivets
    put_px(img, 10, 18, col("kuro", 5))
    put_px(img, 11, 18, col("kuro", 5))
    put_px(img, 10, 19, col("kuro", 5))
    for rx, ry in ((9, 21), (13, 22), (17, 22), (21, 21)):
        put_px(img, rx, ry, col("kuro", 5 if rx <= 17 else 4))

    # Feet highlights
    put_px(img, 10, 27, col("kuro", 3))
    put_px(img, 20, 27, col("kuro", 2))

    # 3. Broken spout jutting left (y=15..23, x=1..7) with jagged chipped bore
    spout_pixels = {
        # Outline & dark hollow bore
        (3, 14): 0, (4, 14): 0,
        (1, 15): 0, (2, 15): 5, (3, 15): 0, (4, 15): 4, (5, 15): 0,
        (1, 16): 0, (2, 16): 0, (3, 16): 0, (4, 16): 5, (5, 16): 3, (6, 16): 0,
        (1, 17): 0, (2, 17): 4, (3, 17): 3, (4, 17): 0, (5, 17): 4, (6, 17): 3, (7, 17): 0,
        (2, 18): 0, (3, 18): 3, (4, 18): 4, (5, 18): 3, (6, 18): 2, (7, 18): 3,
        (3, 19): 0, (4, 19): 3, (5, 19): 2, (6, 19): 2, (7, 19): 2,
        (4, 20): 0, (5, 20): 2, (6, 20): 1, (7, 20): 2,
        (5, 21): 0, (6, 21): 1, (7, 21): 2,
        (5, 22): 0, (6, 22): 0, (7, 22): 1,
    }
    for (sx, sy), sh in spout_pixels.items():
        put_px(img, sx, sy, col("kuro", sh))

    # 4. Heavy forged loop handle projecting right (x=23..30, y=15..24) with open hole
    handle_pixels = {
        (24, 15): 0, (25, 15): 0, (26, 15): 0, (27, 15): 0, (28, 15): 0,
        (23, 16): 3, (24, 16): 4, (25, 16): 4, (26, 16): 5, (27, 16): 4, (28, 16): 3, (29, 16): 0,
        (23, 17): 5, (24, 17): 2, (25, 17): 0, (26, 17): 0, (27, 17): 0, (28, 17): 4, (29, 17): 3, (30, 17): 0,
        (24, 18): 0, (28, 18): 0, (29, 18): 3, (30, 18): 0,
        (24, 19): 0, (28, 19): 0, (29, 19): 3, (30, 19): 0,
        (24, 20): 0, (28, 20): 0, (29, 20): 2, (30, 20): 0,
        (24, 21): 0, (28, 21): 0, (29, 21): 2, (30, 21): 0,
        (23, 22): 4, (24, 22): 2, (25, 22): 0, (26, 22): 0, (27, 22): 0, (28, 22): 2, (29, 22): 1, (30, 22): 0,
        (23, 23): 1, (24, 23): 2, (25, 23): 2, (26, 23): 2, (27, 23): 1, (28, 23): 1, (29, 23): 0,
        (24, 24): 0, (25, 24): 0, (26, 24): 0, (27, 24): 0, (28, 24): 0,
    }
    for (hx, hy), sh in handle_pixels.items():
        put_px(img, hx, hy, col("kuro", sh))
    for hy in range(18, 22):
        for hx in range(25, 28):
            put_px(img, hx, hy, (0, 0, 0, 0))

    # 5. Open 3/4 top rim & dark potting soil inside (y=12..16, x=8..22)
    for y in range(12, 17):
        xl, xr = row_spans[y]
        for x in range(xl, xr + 1):
            if y == 12 or x == xl or x == xr:
                put_px(img, x, y, col("kuro", 0))
            elif y == 16:
                if x <= 9 or x >= 21:
                    put_px(img, x, y, col("kuro", 2))
                elif x <= 14:
                    put_px(img, x, y, col("kuro", 5 if x in (11, 12) else 4))
                elif x <= 18:
                    put_px(img, x, y, col("kuro", 3))
                else:
                    put_px(img, x, y, col("kuro", 2))
            elif y == 13 and (x <= 10 or x >= 20):
                put_px(img, x, y, col("kuro", 3 if x <= 10 else 2))
            elif x == xl + 1 or x == xr - 1:
                put_px(img, x, y, col("kuro", 4 if x == xl + 1 else 2))
            else:
                # Soil interior
                if y == 13:
                    put_px(img, x, y, col("soil", 0 if x >= 17 else 1))
                elif y == 14:
                    s_idx = 3 if (x in (12, 14)) else (2 if x <= 16 else 1)
                    put_px(img, x, y, col("soil", s_idx))
                else:
                    s_idx = 2 if x <= 14 else 1
                    put_px(img, x, y, col("soil", s_idx))
    put_px(img, 12, 14, col("soil", 4))
    put_px(img, 10, 15, col("soil", 0))
    put_px(img, 20, 15, col("soil", 0))

    # 6. Three broad green leaves sprouting from the open top
    # Back-center tall broad leaf
    draw_broad_leaf(img, (15.5, 13.2), (14.8, 7.0), (15.8, 1.5), 3.35)
    # Left arching broad leaf (stays cleanly above broken spout)
    draw_broad_leaf(img, (13.3, 13.8), (8.2, 6.8), (2.5, 8.2), 3.15)
    # Right-front arching broad leaf (stays cleanly above heavy loop handle)
    draw_broad_leaf(img, (17.6, 13.9), (22.6, 7.2), (28.2, 9.5), 3.20)

    # Leaf contact shadow accents on front iron rim
    put_px(img, 11, 15, col("kuro", 1))
    put_px(img, 19, 15, col("kuro", 1))
    put_px(img, 20, 16, col("kuro", 1))

    return img


def build_copper_corner_bath():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cx = 23.5

    # 1. Soft grounded contact shadow underneath curved front and three feet
    fill_ellipse_px(img, cx, 26.8, 18.8, 3.6, col("pavement", 1))
    fill_ellipse_px(img, cx, 26.8, 15.5, 2.5, col("pavement", 0))
    for fx in (8.5, 23.5, 38.5):
        fy = 29.2 if fx == 23.5 else 27.5
        fill_ellipse_px(img, fx, fy, 4.0, 1.6, col("pavement", 0))

    # Compute top rim, front rim, and lower body contours per x
    y_back_top = {}
    y_front_rim = {}
    y_body_bot = {}

    for x in range(4, 44):
        dx = abs(x - cx)
        if dx <= 1.5:
            yb = 1
        elif dx <= 3.0:
            yb = 2
        else:
            yb = int(round(2.0 + (dx - 2.5) * (10.0 / 17.0)))
        y_back_top[x] = yb

        t = min(1.0, dx / 19.5)
        yf = int(round(12.0 + 6.0 * math.sqrt(max(0.0, 1.0 - t * t))))
        y_front_rim[x] = max(yb + 1, yf)

        if 5 <= x <= 42:
            tb = min(1.0, dx / 18.6)
            ybot = int(round(20.5 + 6.5 * math.sqrt(max(0.0, 1.0 - tb * tb))))
            y_body_bot[x] = max(y_front_rim[x] + 6, ybot)

    # Build complete copper tub mask
    tub_mask = set()
    for x in range(4, 44):
        y0 = y_back_top[x]
        y1 = y_body_bot[x] if x in y_body_bot else (y_front_rim[x] + 2)
        for y in range(y0, y1 + 1):
            tub_mask.add((x, y))

    # 2. Fill copper exterior apron, rolled rim, raised inner corner wall, and dark water
    panel_seams = {12, 19, 28, 35}
    for (x, y) in tub_mask:
        is_outer = any(
            (nx, ny) not in tub_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer:
            put_px(img, x, y, col("orange", 0))
            continue

        dx = abs(x - cx)
        yb = y_back_top[x]
        yf = y_front_rim[x]
        ybot = y_body_bot.get(x, yf + 2)

        # Rolled back corner rim (2px thick)
        if y <= yb + 1:
            if x < cx - 1:
                sh = 4 if y == yb + 1 else 3
            elif x <= cx + 2:
                sh = 5 if y == yb + 1 else 4
            else:
                sh = 3
            put_px(img, x, y, col("orange", sh))
            continue

        # Rolled wide curved front rim (2px thick: yf-1 and yf)
        if yf - 1 <= y <= yf:
            if x <= 10:
                sh = 3 if y == yf else 4
            elif x <= 21:
                sh = 5 if (y == yf - 1 and 11 <= x <= 18) else 4
            elif x <= 32:
                sh = 4 if y == yf - 1 else 3
            else:
                sh = 3 if y == yf - 1 else 2
            put_px(img, x, y, col("orange", sh))
            continue

        # Interior region between back rim and front rim (yb + 2 <= y <= yf - 2)
        if y <= yf - 2 and 6 <= x <= 41:
            # Horizontal water plane inside raised corner
            y_water = int(round(7.5 + dx * (5.2 / 16.5)))
            if y < y_water:
                # Exposed raised inner copper corner wall
                if x == 23:
                    sh = 1  # corner crease
                elif x == 24:
                    sh = 4  # corner catchlight
                elif x < 23:
                    # Left inner wall faces down-right (away from top-left light)
                    sh = 1 if y == yb + 2 else 2
                else:
                    # Right inner wall faces down-left (catches top-left light)
                    sh = 4 if (y >= yb + 3 and x <= 33) else 3
                put_px(img, x, y, col("orange", sh))
            else:
                # Dark water surface inside basin
                if y == y_water or x <= 7 or x >= 40:
                    w_sh = 0
                elif y == y_water + 1:
                    w_sh = 1 if x < 24 else 2
                elif y == yf - 2:
                    w_sh = 2 if 12 <= x <= 34 else 1
                else:
                    w_sh = 2 if (x >= 22 and y >= y_water + 2) else 1
                put_px(img, x, y, col("glass", w_sh))
            continue

        # Exterior curved front copper apron (y > yf)
        if y == yf + 1:
            # Rim shadow groove
            sh = 1 if 9 <= x <= 24 else 0
        elif y == ybot - 1:
            # Raised lower copper molding band
            if x <= 10:
                sh = 3
            elif x <= 21:
                sh = 4
            elif x <= 31:
                sh = 3
            else:
                sh = 2
        else:
            # Curved cylindrical copper shading (top-left light)
            if x <= 7:
                sh = 2
            elif x <= 11:
                sh = 3
            elif x <= 18:
                sh = 4
            elif x <= 26:
                sh = 3
            elif x <= 35:
                sh = 2
            else:
                sh = 1

            # Dwarven hammered vertical panel seams
            if x in panel_seams:
                sh = max(0, sh - 1)
            elif (x - 1) in panel_seams and x < 30:
                sh = min(5, sh + 1)

        put_px(img, x, y, col("orange", sh))

    # Specular copper highlights on raised corner crest & front swell + panel rivets
    for hx in (22, 23, 24):
        put_px(img, hx, 2, col("orange", 5))
    for hy in range(19, 24):
        put_px(img, 14, hy, col("orange", 5 if hy <= 21 else 4))
        put_px(img, 15, hy, col("orange", 5 if hy <= 20 else 4))
    for sx in (12, 19, 28, 35):
        ry_top = y_front_rim[sx] + 3
        if ry_top < y_body_bot[sx] - 2:
            put_px(img, sx + 1, ry_top, col("orange", 5 if sx <= 20 else 3))
            put_px(img, sx + 1, y_body_bot[sx] - 2, col("orange", 4 if sx <= 20 else 3))

    # Subtle water surface ripples & reflections
    water_ripples = [
        (16, 12, 3), (17, 12, 4), (18, 12, 4), (19, 12, 3),
        (25, 11, 3), (26, 11, 4), (27, 11, 5), (28, 11, 4), (29, 11, 3),
        (20, 14, 3), (21, 14, 4), (22, 14, 5), (23, 14, 4), (24, 14, 3),
        (31, 13, 3), (32, 13, 4), (33, 13, 3),
        (13, 13, 2), (14, 13, 3),
    ]
    for wx, wy, wsh in water_ripples:
        put_px(img, wx, wy, col("glass", wsh))

    # 3. Three blocky stepped iron feet below (left, front-center, right)
    def draw_iron_foot(x0, y0, bias):
        # Upper mounting bracket (4px wide, 2px tall) + blocky lower foot (6px wide, 5px tall)
        fmask = set()
        for y in range(y0, y0 + 2):
            for x in range(x0 + 1, x0 + 5):
                fmask.add((x, y))
        for y in range(y0 + 2, y0 + 6):
            for x in range(x0, x0 + 6):
                fmask.add((x, y))

        for (x, y) in fmask:
            if y == y0 + 2 and (x == x0 or x == x0 + 5):
                put_px(img, x, y, col("steel", max(1, 4 + bias if x == x0 else 2 + bias)))
            else:
                rel_x = x - x0
                if y == y0:
                    sh = 4 + bias if rel_x <= 2 else 3 + bias
                elif y == y0 + 2:
                    sh = 4 + bias if rel_x <= 3 else 3 + bias
                else:
                    if rel_x <= 1:
                        sh = 3 + bias
                    elif rel_x <= 3:
                        sh = 2 + bias
                    else:
                        sh = 1
                sh = max(1, min(5, sh))
                put_px(img, x, y, col("steel", sh))
        # Forged rivet on upper bracket
        put_px(img, x0 + 2, y0 + 1, col("steel", 5 if bias >= 0 else 4))
        outline_mask_4(img, fmask, col("steel", 0))

    draw_iron_foot(6, 22, 0)
    draw_iron_foot(21, 24, 0)
    draw_iron_foot(36, 22, -1)

    return img


def draw_iron_runner(img, x_end, y_mid, curl_cx, curl_cy, curl_r, rad, shade_bias):
    w, h = img.size
    samples = []
    # Horizontal runner bar
    steps_bar = 60
    x_join = curl_cx + 0.5
    for i in range(steps_bar + 1):
        t = i / steps_bar
        bx = x_end * (1.0 - t) + x_join * t
        by = y_mid
        samples.append((bx, by, 0.0, -1.0, rad))
    # Rear kick-tail bevel
    samples.append((x_end + 1.0, y_mid - 0.6, 0.3, -0.95, rad * 0.85))

    # Front upward curl lifting cleanly off the ground into an inward forged scroll
    steps_curl = 90
    for i in range(steps_curl + 1):
        t = i / steps_curl
        ang = math.radians(85.0 + t * 265.0)
        r_cur = curl_r * (1.0 - 0.50 * (t ** 1.45))
        bx = curl_cx + r_cur * math.cos(ang)
        by = curl_cy + r_cur * math.sin(ang)
        nx = math.cos(ang)
        ny = math.sin(ang)
        r_thick = rad * (1.0 - 0.25 * t)
        samples.append((bx, by, nx, ny, r_thick))

    interior = {}
    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_s = None
            for s in samples:
                d = math.hypot(x - s[0], y - s[1])
                if d <= s[4] and d < best_d:
                    best_d = d
                    best_s = s
            if best_s is not None:
                interior[(x, y)] = best_s

    mask = set(interior.keys())
    for (x, y), (bx, by, nx, ny, r_thick) in interior.items():
        # Broad 3/4 top surface on upper side of ribbon; shaded front/underside edge
        dy = y - by
        dx = x - bx
        light = -(dx * 0.55 + dy * 0.85)
        if light > 0.45:
            sh = 5
        elif light > -0.10:
            sh = 4
        elif light > -0.60:
            sh = 3
        else:
            sh = 2
        sh = max(1, min(6, sh + shade_bias))
        put_px(img, x, y, col("steel", sh))

    outline_mask_4(img, mask, col("steel", 0))


def draw_stave_poly(img, poly_pts, shade_shift=0):
    w, h = img.size
    tmp = Image.new("L", (w, h), 0)
    tdraw = ImageDraw.Draw(tmp)
    tdraw.polygon(poly_pts, fill=255)

    mask = set()
    for y in range(h):
        for x in range(w):
            if tmp.getpixel((x, y)) > 0:
                mask.add((x, y))

    # Compute stave spine from base midpoint to tip midpoint
    bx = 0.5 * (poly_pts[0][0] + poly_pts[1][0])
    by = 0.5 * (poly_pts[0][1] + poly_pts[1][1])
    tx = poly_pts[3][0]
    ty = poly_pts[3][1]
    vx = tx - bx
    vy = ty - by
    vlen = max(1e-6, math.hypot(vx, vy))
    ux, uy = vx / vlen, vy / vlen
    # Perpendicular left/top-left vector
    px_v, py_v = uy, -ux
    if px_v * (-0.7) + py_v * (-0.7) < 0:
        px_v, py_v = -px_v, -py_v

    for (x, y) in mask:
        rx = x - bx
        ry = y - by
        along = (rx * ux + ry * uy) / vlen
        across = rx * px_v + ry * py_v

        # Top 3/4 end-grain bevel near tip
        if (x, y - 1) not in mask and along > 0.72:
            sh = 6 if across >= -0.3 else 5
        elif along > 0.86:
            sh = 5 if across >= -0.5 else 4
        else:
            if across > 1.1:
                sh = 5
            elif across > 0.25:
                sh = 4
            elif across > -0.75:
                # Subtle wood grain variation
                sh = 4 if ((x + y) % 5 == 0) else 3
            else:
                sh = 2 if along > 0.35 else 1

        sh = max(1, min(6, sh + shade_shift))
        put_px(img, x, y, col("cedar", sh))

    outline_mask_4(img, mask, col("cedar", 0))
    return mask


def build_barrel_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Grounded contact shadow under runners & sled chassis (curls float cleanly above ground)
    for y in range(21, 24):
        for x in range(13, 40):
            put_px(img, x, y, col("pavement", 1 if y in (21, 23) else 0))
    for y in range(28, 31):
        for x in range(10, 42):
            if (x == 10 or x == 41) and y == 30:
                continue
            put_px(img, x, y, col("pavement", 0 if (y == 29 and 12 <= x <= 39) else 1))
    fill_ellipse_px(img, 25.5, 25.5, 13.0, 3.4, col("pavement", 1))
    fill_ellipse_px(img, 25.5, 25.8, 10.5, 2.2, col("pavement", 0))
    # Faint ground shadow directly below raised front runner curls (leaving gap above)
    for x in range(5, 10):
        put_px(img, x, 29, col("pavement", 1))

    # 2. Far broad iron runner (3/4 background depth, curling high at x=6..14, y=7..20)
    draw_iron_runner(img, x_end=38.0, y_mid=20.2, curl_cx=12.0, curl_cy=14.4, curl_r=5.6, rad=1.25, shade_bias=-1)

    # 3. Sled wooden deck, front spreader cross-bar, and far stanchions (darkwood)
    # Front wooden cross-bar tying far runner to near runner
    cross_mask = set()
    for y in range(19, 27):
        for x in range(13, 16):
            cross_mask.add((x, y))
    # Rear cross-strut
    for y in range(19, 27):
        for x in range(33, 36):
            cross_mask.add((x, y))
    # Main sled wooden platform deck (top plane y=16..22, front skirt y=23..24)
    for y in range(16, 25):
        xl = 14 if y >= 18 else 15
        xr = 37 if y >= 18 else 36
        for x in range(xl, xr + 1):
            cross_mask.add((x, y))

    for (x, y) in cross_mask:
        if y <= 22:
            # Visible 3/4 wooden sled deck top plane with plank lines
            if y in (18, 20):
                sh = 3
            else:
                sh = 5 if (x <= 22 and y <= 19) else 4
        elif y == 23:
            sh = 3 if x <= 24 else 2
        else:
            sh = 2 if x <= 22 else 1
        put_px(img, x, y, col("darkwood", sh))
    outline_mask_4(img, cross_mask, col("darkwood", 0))

    # 4. Five stout barrel staves fanning upward behind the single leather sled seat
    # Each stave has 5 vertices: base-left, base-right, top-right, tip-peak, top-left
    staves_back = [
        # Stave 1 (far-top stave rising behind far corner of seat)
        [(22, 13), (26, 13), (25, 3), (23, 1), (20, 3)],
        # Stave 2 (upper-rear stave, clear V-gap from Stave 1)
        [(26, 13), (29, 14), (33, 3), (31, 1), (28, 3)],
        # Stave 3 (center-rear stave fanning up-right)
        [(28, 14), (31, 16), (40, 6), (39, 3), (36, 4)],
        # Stave 4 (lower-rear stave fanning out-right)
        [(29, 16), (31, 19), (45, 12), (45, 9), (42, 8)],
    ]
    stave_5_front = [(28, 19), (30, 22), (45, 20), (46, 17), (43, 15)]

    all_stave_masks = []
    for idx, poly in enumerate(staves_back):
        m = draw_stave_poly(img, poly, shade_shift=(0 if idx <= 1 else -1))
        all_stave_masks.append(m)

    # 5. Single padded leather sled seat (brick ramp: top plane y=12..18, front bolster y=19..22)
    seat_mask = set()
    for y in range(12, 23):
        for x in range(15, 31):
            if y == 12 and (x <= 16 or x >= 29):
                continue
            if y == 22 and (x == 15 or x == 30):
                continue
            seat_mask.add((x, y))

    for (x, y) in seat_mask:
        if y <= 18:
            # Plush 3/4 top cushion surface
            if y <= 14 and x <= 25:
                sh = 6 if (y == 13 and 17 <= x <= 22) else 5
            elif x <= 20:
                sh = 5 if y <= 16 else 4
            elif x <= 26:
                sh = 4 if y <= 16 else 3
            else:
                sh = 3
        elif y == 19:
            # Front cushion roll highlight
            sh = 5 if x <= 22 else 4
        else:
            # Front vertical leather skirt
            sh = 3 if x <= 20 else (2 if x <= 26 else 1)
        put_px(img, x, y, col("brick", sh))

    # Tufted leather cushion dimples on top plane & iron upholstery studs on front skirt
    for tx, ty in ((20, 15), (25, 15)):
        put_px(img, tx, ty, col("brick", 1))
        put_px(img, tx + 1, ty + 1, col("brick", 5))
    for sx in (17, 21, 25, 28):
        put_px(img, sx, 20, col("steel", 5 if sx <= 25 else 4))

    outline_mask_4(img, seat_mask, col("brick", 0))

    # Draw Stave 5 wrapping right behind/beside the near-back corner of the leather seat
    m5 = draw_stave_poly(img, stave_5_front, shade_shift=-1)
    all_stave_masks.append(m5)

    # Dwarven riveted iron barrel-hoop strap arcing across all 5 staves
    union_staves = set().union(*all_stave_masks)
    hoop_cx, hoop_cy = 24.5, 16.5
    for (x, y) in union_staves:
        if (x, y) in seat_mask:
            continue
        r = math.hypot(x - hoop_cx, y - hoop_cy)
        # Keep stave seams intact; draw iron strap inside stave interiors
        is_stave_interior = any(
            all((x + dx, y + dy) in sm for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            for sm in all_stave_masks
        )
        if not is_stave_interior:
            continue
        if 8.2 <= r <= 10.6:
            if r < 8.7 or r > 10.1:
                put_px(img, x, y, col("steel", 0))
            else:
                sh = 4 if y <= 12 else (3 if y <= 16 else 2)
                put_px(img, x, y, col("steel", sh))

    # One gleaming iron rivet centered on the barrel hoop of each of the 5 staves
    hoop_rivets = [(23, 8), (29, 8), (33, 11), (34, 14), (34, 18)]
    for rx, ry in hoop_rivets:
        put_px(img, rx, ry, col("steel", 5))

    # 6. Near wooden stanchions & foreground broad iron runner curling above the ground at front
    for sx_base in (16, 32):
        st_mask = {(sx_base, 24), (sx_base + 1, 24), (sx_base, 25), (sx_base + 1, 25), (sx_base, 26), (sx_base + 1, 26)}
        for (sx, sy) in st_mask:
            put_px(img, sx, sy, col("darkwood", 4 if sx == sx_base else 2))
        outline_mask_4(img, st_mask, col("darkwood", 0))

    draw_iron_runner(img, x_end=39.5, y_mid=27.3, curl_cx=7.5, curl_cy=21.2, curl_r=5.8, rad=1.35, shade_bias=0)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid semi-transparent alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-iron-kettle-planter", (32, 32), build_iron_kettle_planter()),
        ("fa-dwarven-copper-corner-bath", (48, 32), build_copper_corner_bath()),
        ("fa-dwarven-slat-backed-barrel-sled", (48, 32), build_barrel_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()