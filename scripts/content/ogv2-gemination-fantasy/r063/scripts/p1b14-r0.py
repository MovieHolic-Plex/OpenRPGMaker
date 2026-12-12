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


RAMP_RGBA = {
    name: [(*hex_to_rgb(c), 255) for c in shades]
    for name, shades in PALETTE.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def composite_over(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if c[3] == 255:
                dp[x, y] = c


def add_4_outline(layer, color_fn):
    w, h = layer.size
    src = layer.copy()
    sp = src.load()
    dp = layer.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 0:
                neighbors = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and sp[nx, ny][3] == 255:
                        neighbors.append(sp[nx, ny])
                if neighbors:
                    dp[x, y] = color_fn(x, y, neighbors)


def draw_pleated_fan(size, pleats, stem_box, lit_bias=0):
    """Draw a single folded palm fan with stepped green tips and tan stem ribs."""
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    foliage_rgbs = {c[:3] for c in RAMP_RGBA["foliage"]}

    # Pleats: list of (x_left, y_top, y_bot) for each 2px accordion fold
    for i, (xl, y_top, y_bot) in enumerate(pleats):
        for y in range(y_top, y_bot + 1):
            dist_from_tip = y - y_top
            # Left lit facet of the accordion fold
            if dist_from_tip <= 1:
                c_left = col("foliage", max(3, min(6, 6 + lit_bias)))
            elif dist_from_tip <= 5:
                c_left = col("foliage", max(2, min(6, 5 + lit_bias)))
            else:
                c_left = col("foliage", max(2, min(6, 4 + lit_bias)))

            # Right shaded facet of the accordion fold
            if dist_from_tip <= 2:
                c_right = col("foliage", max(1, min(5, 3 + lit_bias)))
            elif dist_from_tip <= 7:
                c_right = col("foliage", max(1, min(5, 2 + lit_bias)))
            else:
                c_right = col("foliage", 1)

            px(layer, xl, y, c_left)
            px(layer, xl + 1, y, c_right)

    # Tapered lower palm base & stem converging into the crate
    sx1, sy1, sx2, sy2 = stem_box
    for y in range(sy1, sy2 + 1):
        for x in range(sx1, sx2 + 1):
            u = (x - sx1) / max(1, sx2 - sx1)
            if y == sy1:
                # Ribbed cuff transition where green pleats meet tan palm ribs
                if (x - sx1) % 2 == 0:
                    px(layer, x, y, col("straw", 4 if u < 0.5 else 3))
                else:
                    px(layer, x, y, col("foliage", 3 if u < 0.5 else 2))
            else:
                if u < 0.34:
                    px(layer, x, y, col("straw", 5))
                elif u < 0.67:
                    px(layer, x, y, col("straw", 3))
                else:
                    px(layer, x, y, col("straw", 2))

    def fan_outline_color(_x, _y, neighbors):
        for nb in neighbors:
            if nb[:3] in foliage_rgbs:
                return col("foliage", 0)
        return col("straw", 0)

    add_4_outline(layer, fan_outline_color)
    return layer


def build_coastal_crate_of_fans():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the crate
    hline(img, 3, 28, 29, col("pavement", 0))
    hline(img, 5, 26, 29, col("ink", 0))
    hline(img, 5, 26, 30, col("pavement", 0))
    hline(img, 8, 23, 30, col("ink", 0))

    # 2. Low blue shipping crate: 3/4 top plane & dark open cavity (y = 14..19)
    hline(img, 4, 27, 14, col("blue", 0))
    hline(img, 4, 15, 15, col("blue", 4))
    hline(img, 16, 27, 15, col("blue", 3))
    vline(img, 3, 15, 19, col("blue", 0))
    vline(img, 28, 15, 19, col("blue", 0))

    # Left & right top side rails
    vline(img, 4, 15, 17, col("blue", 5))
    vline(img, 4, 18, 19, col("blue", 4))
    vline(img, 5, 16, 19, col("blue", 2))

    vline(img, 26, 16, 19, col("blue", 1))
    vline(img, 27, 15, 17, col("blue", 3))
    vline(img, 27, 18, 19, col("blue", 2))

    # Inner crate shadow cavity
    hline(img, 6, 25, 16, col("blue", 1))
    rect(img, 6, 17, 25, 19, col("glass", 0))
    hline(img, 6, 10, 17, col("blue", 0))

    # 3. Three folded palm fans rising out of the crate cavity
    # Left fan (spreading up-left with stepped tips)
    left_fan = draw_pleated_fan(
        (32, 32),
        pleats=[
            (3, 8, 12),
            (5, 6, 14),
            (7, 5, 15),
            (9, 6, 15),
        ],
        stem_box=(6, 15, 10, 19),
        lit_bias=0,
    )
    composite_over(img, left_fan)

    # Right fan (spreading up-right with stepped tips, slightly shaded)
    right_fan = draw_pleated_fan(
        (32, 32),
        pleats=[
            (21, 6, 15),
            (23, 5, 15),
            (25, 6, 14),
            (27, 8, 12),
        ],
        stem_box=(21, 15, 25, 19),
        lit_bias=-1,
    )
    composite_over(img, right_fan)

    # Center tallest fan (5 stepped pleats spreading symmetrically in front)
    center_fan = draw_pleated_fan(
        (32, 32),
        pleats=[
            (11, 6, 12),
            (13, 4, 14),
            (15, 2, 15),
            (17, 4, 14),
            (19, 6, 12),
        ],
        stem_box=(13, 15, 18, 19),
        lit_bias=0,
    )
    composite_over(img, center_fan)

    # 4. Crate front face overlapping fan bases (y = 19..29)
    hline(img, 5, 26, 19, col("blue", 1))
    hline(img, 4, 16, 20, col("blue", 5))
    hline(img, 17, 27, 20, col("blue", 4))

    # Outlines of crate front face
    vline(img, 3, 20, 28, col("blue", 0))
    vline(img, 28, 20, 28, col("blue", 0))
    hline(img, 4, 27, 29, col("blue", 0))

    # Upper front blue slat (y = 21..24)
    for y in range(21, 25):
        for x in range(6, 26):
            if y == 24:
                c = col("blue", 1)
            elif x < 13:
                c = col("blue", 4)
            elif x < 20:
                c = col("blue", 3)
            else:
                c = col("blue", 2)
            px(img, x, y, c)
    # Subtle woodgrain streaks on upper slat
    hline(img, 11, 13, 23, col("tile", 3))
    hline(img, 19, 21, 21, col("blue", 3))

    # Dark slat gap across crate front (y = 25)
    hline(img, 6, 25, 25, col("blue", 0))

    # Lower front blue slat (y = 26..28)
    hline(img, 6, 15, 26, col("blue", 4))
    hline(img, 16, 25, 26, col("blue", 3))
    hline(img, 6, 16, 27, col("blue", 3))
    hline(img, 17, 25, 27, col("blue", 2))
    hline(img, 6, 25, 28, col("blue", 1))
    hline(img, 9, 12, 27, col("tile", 4))

    # Vertical corner posts & steel nail heads
    vline(img, 4, 20, 22, col("blue", 5))
    vline(img, 4, 23, 28, col("blue", 4))
    vline(img, 5, 21, 28, col("blue", 3))
    px(img, 5, 22, col("steel", 5))
    px(img, 5, 27, col("steel", 4))

    vline(img, 26, 21, 28, col("blue", 2))
    vline(img, 27, 20, 28, col("blue", 1))
    px(img, 26, 22, col("steel", 3))
    px(img, 26, 27, col("steel", 2))

    # 5. Tan rope binding lashed around the upper front slat
    # Cast shadow under horizontal rope band
    hline(img, 6, 25, 24, col("blue", 0))

    # Horizontal twisted double-strand tan rope across upper slat (y = 21..23)
    hline(img, 6, 25, 21, col("straw", 0))
    for x in range(6, 26):
        twist = (x % 2 == 0)
        if x < 16:
            c_top = col("straw", 5 if twist else 3)
            c_bot = col("straw", 3 if twist else 4)
        else:
            c_top = col("straw", 4 if twist else 2)
            c_bot = col("straw", 2 if twist else 3)
        px(img, x, 22, c_top)
        px(img, x, 23, c_bot)

    # Left & right vertical rope wraps binding over top of front slat into slat gap
    for rx in (8, 22):
        lit = (rx < 16)
        px(img, rx, 19, col("straw", 4 if lit else 3))
        px(img, rx + 1, 19, col("straw", 3 if lit else 2))
        px(img, rx, 20, col("straw", 5 if lit else 4))
        px(img, rx + 1, 20, col("straw", 4 if lit else 3))
        for ry in range(21, 25):
            px(img, rx, ry, col("straw", 5 if (ry % 2 == 1 and lit) else 3))
            px(img, rx + 1, ry, col("straw", 3 if (ry % 2 == 0) else 2))
            px(img, rx + 2, ry, col("blue", 0))
        px(img, rx, 25, col("straw", 1))
        px(img, rx + 1, 25, col("straw", 0))

    # Center reef knot & hanging rope tails on the front slat
    rect(img, 14, 21, 17, 24, col("straw", 0))
    px(img, 14, 21, col("straw", 5))
    px(img, 15, 21, col("cream", 5))
    px(img, 16, 21, col("straw", 4))
    px(img, 14, 22, col("straw", 4))
    px(img, 15, 22, col("straw", 5))
    px(img, 16, 22, col("straw", 3))
    px(img, 17, 22, col("straw", 2))
    px(img, 15, 23, col("straw", 3))
    px(img, 16, 23, col("straw", 4))
    # Hanging rope ends
    px(img, 14, 25, col("straw", 4))
    px(img, 14, 26, col("straw", 3))
    px(img, 15, 26, col("blue", 1))
    px(img, 17, 25, col("straw", 3))
    px(img, 17, 26, col("straw", 2))
    px(img, 18, 26, col("blue", 1))

    return img


def build_ferry_hat_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow
    hline(img, 4, 27, 29, col("pavement", 0))
    hline(img, 6, 25, 29, col("darkwood", 0))
    hline(img, 7, 24, 30, col("pavement", 0))
    hline(img, 10, 21, 30, col("darkwood", 0))

    # 2. Wide rush hamper: back rolled rim & dark interior opening (y = 11..18)
    hline(img, 8, 23, 11, col("darkwood", 0))
    px(img, 5, 12, col("darkwood", 0))
    px(img, 6, 12, col("darkwood", 0))
    px(img, 7, 12, col("darkwood", 0))
    px(img, 24, 12, col("darkwood", 0))
    px(img, 25, 12, col("darkwood", 0))
    px(img, 26, 12, col("darkwood", 0))
    for x in range(8, 24):
        twist = (x % 3 == 0)
        if x < 16:
            px(img, x, 12, col("wood", 5 if twist else 4))
        else:
            px(img, x, 12, col("wood", 3 if twist else 2))

    # Row 13..17 back rim walls & deep dark interior cavity
    rim_spans = {
        13: (3, 28),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
    }
    for y, (xl, xr) in rim_spans.items():
        px(img, xl, y, col("darkwood", 0))
        px(img, xr, y, col("darkwood", 0))
        px(img, xl + 1, y, col("wood", 5 if y < 16 else 4))
        px(img, xr - 1, y, col("wood", 2 if y < 16 else 1))
        for x in range(xl + 2, xr - 1):
            if y == 13 and (x <= 7 or x >= 24):
                px(img, x, y, col("wood", 4 if x < 16 else 2))
            elif x <= 6:
                px(img, x, y, col("darkwood", 2 if (x + y) % 2 == 0 else 1))
            else:
                px(img, x, y, col("darkwood", 1 if y == 13 else 0))

    # 3. Hat 1: Back-left conical ferry hat resting on edge inside the hamper
    hat1 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y in range(3, 18):
        t = (y - 3) / 14.0
        xl = int(round(10.0 - 5.6 * t))
        xr = int(round(10.0 + 7.2 * t))
        for x in range(xl, xr + 1):
            if y <= 4:
                # Pointed crown woven cap
                px(hat1, x, y, col("wood", 3 if x <= 10 else 2))
            else:
                u = (x - xl) / max(1.0, float(xr - xl))
                if u < 0.25:
                    s = 5
                elif u < 0.52:
                    s = 4
                elif u < 0.78:
                    s = 3
                else:
                    s = 2
                # Concentric woven bamboo ribs
                ring = (y - 3 + (1 if abs(u - 0.45) > 0.28 else 0)) % 3 == 0
                if ring:
                    s = max(1, s - 1)
                px(hat1, x, y, col("straw", s))

    add_4_outline(hat1, lambda _x, _y, _n: col("straw", 0))
    composite_over(img, hat1)

    # 4. Hamper dark woven front body, side handles, and front rolled rim (overlapping Hat 1 base)
    body_spans = {
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (4, 27),
        27: (4, 27),
        28: (5, 26),
        29: (7, 24),
    }

    # Front rim top row per x across the hamper opening
    def front_rim_y(x):
        if x <= 4 or x >= 27:
            return 16
        if x <= 8 or x >= 23:
            return 17
        return 18

    # Fill dark woven rush front below the front rim
    for y in range(17, 30):
        xl, xr = body_spans[y]
        for x in range(xl, xr + 1):
            ry = front_rim_y(x)
            if y < ry:
                continue
            if y == 29 or x == xl or x == xr or (y == 28 and (x <= 6 or x >= 25)):
                px(img, x, y, col("darkwood", 0))
                continue

            if y == ry:
                # Braided front rim top
                twist = (x % 3 == 0)
                if x < 12:
                    px(img, x, y, col("wood", 5 if twist else 4))
                elif x < 21:
                    px(img, x, y, col("wood", 4 if twist else 3))
                else:
                    px(img, x, y, col("darkwood", 4 if twist else 3))
            elif y == ry + 1:
                # Rim underside lip crease
                px(img, x, y, col("darkwood", 1 if x < 18 else 0))
            else:
                # Dark woven rush basketweave pattern
                cell = ((x + (y % 2)) // 2) % 2 == 0
                if y >= 27:
                    c = col("darkwood", 2 if cell else 1)
                elif x <= 10:
                    if cell:
                        c = col("wood", 4 if (x <= 7 and y <= 23) else 3)
                    else:
                        c = col("darkwood", 2)
                elif x <= 20:
                    c = col("darkwood", 3 if cell else 1)
                else:
                    c = col("darkwood", 2 if cell else 1)
                px(img, x, y, c)

    # Woven side handles on left & right of hamper
    vline(img, 1, 16, 19, col("darkwood", 0))
    px(img, 2, 15, col("darkwood", 0))
    px(img, 2, 20, col("darkwood", 0))
    px(img, 2, 16, col("wood", 5))
    px(img, 2, 17, col("wood", 4))
    px(img, 2, 18, col("wood", 5))
    px(img, 2, 19, col("wood", 3))

    vline(img, 30, 16, 19, col("darkwood", 0))
    px(img, 29, 15, col("darkwood", 0))
    px(img, 29, 20, col("darkwood", 0))
    px(img, 29, 16, col("darkwood", 4))
    px(img, 29, 17, col("darkwood", 3))
    px(img, 29, 18, col("darkwood", 4))
    px(img, 29, 19, col("darkwood", 2))

    # 5. Hat 2: Front-right conical ferry hat with pale brim projecting over dark woven front
    def hat2_brim_y(x):
        u = (x - 12) / 16.0
        u = max(0.0, min(1.0, u))
        base = 17.0 * (1.0 - u) + 16.0 * u
        sag = 5.6 * math.sin(math.pi * u)
        return int(round(base + sag))

    # Cast shadow on the dark woven hamper front directly underneath the projecting pale brim
    for x in range(12, 28):
        by = hat2_brim_y(x)
        for dy, shade in ((2, 0), (3, 1)):
            sy = by + dy
            if sy in body_spans:
                bxl, bxr = body_spans[sy]
                if bxl < x < bxr and sy > front_rim_y(x):
                    px(img, x, sy, col("darkwood", shade))

    hat2 = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    apex_x, apex_y = 21, 3
    for x in range(12, 29):
        by = hat2_brim_y(x)
        # Cone slope top y for this column x
        if x == apex_x:
            y_start = apex_y
        elif x < apex_x:
            # Left cone slope from (21, 3) to (12, 17)
            y_start = int(math.ceil(apex_y + (17.0 - apex_y) * (apex_x - x) / (apex_x - 12.0)))
        else:
            # Right cone slope from (21, 3) to (28, 16)
            y_start = int(math.ceil(apex_y + (16.0 - apex_y) * (x - apex_x) / (28.0 - apex_x)))

        for y in range(y_start, by + 1):
            dist_to_brim = by - y
            if dist_to_brim <= 1:
                # Wide pale woven brim projecting over the dark woven front
                if x <= 21:
                    c = col("cream", 6 if dist_to_brim == 1 else 5)
                elif x <= 25:
                    c = col("cream", 5 if dist_to_brim == 1 else 4)
                else:
                    c = col("cream", 4 if dist_to_brim == 1 else 3)
                px(hat2, x, y, c)
            elif dist_to_brim == 2:
                # Inner bamboo brim binding ring
                px(hat2, x, y, col("cream", 3 if x <= 20 else 2))
            elif y <= 4:
                # Pointed crown apex binding cap
                px(hat2, x, y, col("wood", 4 if x <= apex_x else 2))
            else:
                # Radial 3D conical shading from top-left light
                slope = (x - apex_x) / max(1.0, float(y - apex_y + 0.5))
                if slope < -0.42:
                    s = 6
                elif slope < -0.15:
                    s = 5
                elif slope < 0.14:
                    s = 4
                elif slope < 0.36:
                    s = 3
                else:
                    s = 2
                # Subtle concentric straw ribs
                ray_len = math.hypot(x - apex_x, y - apex_y)
                if int(round(ray_len)) in (5, 9, 13):
                    s = max(2, s - 1)
                px(hat2, x, y, col("cream", s))

    add_4_outline(hat2, lambda x, y, _n: col("straw", 0) if y <= 18 else col("cream", 0))
    composite_over(img, hat2)

    return img


def build_salvaged_ship_nameboard():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the ground beneath the board & lifted scroll ends
    hline(img, 6, 41, 14, col("pavement", 0))
    hline(img, 9, 38, 14, col("ink", 0))
    # Thinner shadow under the chipped bottom V-notch
    px(img, 26, 14, col("pavement", 0))
    px(img, 27, 14, col("pavement", 0))
    px(img, 26, 13, col("ink", 0))
    px(img, 27, 13, col("ink", 0))
    # Soft shadow taps beneath the upward-curling scroll ends
    hline(img, 3, 7, 13, col("pavement", 0))
    hline(img, 40, 44, 13, col("pavement", 0))

    # 2. Main teak nameboard broad top plane (x = 8..39, y = 3..8)
    hline(img, 9, 38, 3, col("wood", 0))

    # Raised top-back teak border molding (y = 4)
    for x in range(8, 40):
        if x < 22:
            c = col("floorwood", 5 if x in (11, 12, 17, 18) else 4)
        elif x < 33:
            c = col("floorwood", 4 if x in (26, 27) else 3)
        else:
            c = col("floorwood", 2)
        px(img, x, 4, c)

    # Recessed carved dark-oiled teak panel (y = 5..7)
    for y in range(5, 8):
        for x in range(8, 40):
            if y == 5:
                c = col("floorwood", 1)
            elif (x + y) % 5 == 0:
                c = col("wood", 3)
            else:
                c = col("floorwood", 2)
            px(img, x, y, c)

    # Front teak top-plane bevel lip (y = 8)
    for x in range(8, 40):
        if x < 25:
            c = col("floorwood", 4 if x % 6 != 0 else 5)
        else:
            c = col("floorwood", 3)
        px(img, x, 8, c)

    # 3. Gold wave carved across the broad teak top (3 rhythmic breaking wave scrolls, x = 9..38)
    for cycle in range(3):
        bx = 9 + cycle * 10
        # Carved dark wood recess pockets around & inside the wave curl
        for rx, ry in (
            (3, 7), (4, 6), (5, 6), (6, 5), (6, 6), (7, 6), (8, 6), (2, 4), (7, 4),
        ):
            px(img, bx + rx, ry, col("floorwood", 0))

        # Gold wave crest, curling foam tip, rising back, and rolling trough
        wave_pixels = [
            (0, 7, 3),
            (1, 6, 4), (1, 7, 2),
            (2, 6, 4), (2, 7, 3),
            (3, 5, 5), (3, 6, 3),
            (4, 4, 5), (4, 5, 4),
            (5, 4, 5), (5, 5, 3),
            (6, 4, 4), (6, 7, 2),
            (7, 5, 5), (7, 7, 3),
            (8, 7, 3),
            (9, 6, 4), (9, 7, 2),
        ]
        for wx, wy, shade in wave_pixels:
            # Slight rightward darkening across the 48px span for top-left light
            adj = shade - (1 if (cycle == 2 and shade >= 4 and wy >= 6) else 0)
            px(img, bx + wx, wy, col("yellow", adj))

    # 4. Chipped blue front edge (x = 8..39, y = 9..13)
    for x in range(8, 40):
        px(img, x, 9, col("blue", 5 if x < 13 else (4 if x < 26 else 3)))
        px(img, x, 10, col("blue", 3 if x < 28 else 2))
        px(img, x, 11, col("blue", 2 if x < 31 else 1))
        px(img, x, 12, col("blue", 1))
        px(img, x, 13, col("blue", 0))

    # Salt-weathered scuff highlights along the blue front molding
    hline(img, 18, 21, 10, col("blue", 4))
    hline(img, 29, 31, 11, col("tile", 3))

    # Chip A: Flaked top-front paint chip revealing raw teak underneath (x = 13..16, y = 9..10)
    px(img, 13, 9, col("floorwood", 3))
    px(img, 14, 9, col("floorwood", 4))
    px(img, 15, 9, col("floorwood", 4))
    px(img, 16, 9, col("wood", 3))
    px(img, 14, 10, col("floorwood", 2))
    px(img, 15, 10, col("floorwood", 3))
    # Crisp bright flaked paint rim around Chip A
    px(img, 12, 9, col("blue", 5))
    px(img, 13, 10, col("blue", 5))
    px(img, 14, 11, col("blue", 4))
    px(img, 15, 11, col("blue", 4))
    px(img, 16, 10, col("blue", 4))

    # Chip B: Deep physical V-notch gouged out of lower blue front edge (x = 25..28, y = 10..13)
    px(img, 26, 12, col("wood", 0))
    px(img, 27, 12, col("wood", 0))
    px(img, 25, 12, col("wood", 1))
    px(img, 28, 12, col("blue", 0))
    px(img, 25, 11, col("floorwood", 3))
    px(img, 26, 11, col("floorwood", 2))
    px(img, 27, 11, col("wood", 3))
    px(img, 26, 10, col("floorwood", 3))
    # Flaked blue paint lip framing the V-notch
    px(img, 24, 11, col("blue", 4))
    px(img, 25, 10, col("blue", 4))
    px(img, 27, 10, col("blue", 4))
    px(img, 28, 11, col("blue", 3))

    # Chip C: Weathered paint chip near right end (x = 33..35, y = 9..10)
    px(img, 33, 9, col("floorwood", 3))
    px(img, 34, 9, col("floorwood", 3))
    px(img, 35, 9, col("wood", 3))
    px(img, 34, 10, col("wood", 2))
    px(img, 33, 10, col("blue", 4))
    px(img, 35, 10, col("blue", 3))

    # 5. Left curling scroll end (volute rising to y = 1..6 above the chipped blue front edge)
    left_scroll = [
        # Top outline & raised teak curl crest
        (3, 1, "wood", 0), (4, 1, "wood", 0), (5, 1, "wood", 0), (6, 1, "wood", 0),
        (2, 2, "wood", 0), (3, 2, "floorwood", 5), (4, 2, "floorwood", 5),
        (5, 2, "floorwood", 4), (6, 2, "floorwood", 4), (7, 2, "wood", 0),
        # Inward spiral volute with carved groove & gilded eye
        (1, 3, "wood", 0), (2, 3, "floorwood", 5), (3, 3, "floorwood", 4),
        (4, 3, "floorwood", 1), (5, 3, "floorwood", 1), (6, 3, "yellow", 4),
        (7, 3, "floorwood", 3), (8, 3, "wood", 0),
        (1, 4, "wood", 0), (2, 4, "floorwood", 5), (3, 4, "yellow", 4),
        (4, 4, "floorwood", 1), (5, 4, "yellow", 5), (6, 4, "floorwood", 1),
        (7, 4, "floorwood", 4),
        (1, 5, "wood", 0), (2, 5, "floorwood", 4), (3, 5, "yellow", 3),
        (4, 5, "floorwood", 2), (5, 5, "floorwood", 2), (6, 5, "floorwood", 2),
        (7, 5, "floorwood", 3),
        (1, 6, "wood", 0), (2, 6, "floorwood", 4), (3, 6, "floorwood", 4),
        (4, 6, "floorwood", 3), (5, 6, "floorwood", 3), (6, 6, "floorwood", 3),
        (7, 6, "floorwood", 3), (8, 6, "yellow", 3),
        (2, 7, "wood", 0), (3, 7, "floorwood", 3), (4, 7, "floorwood", 4),
        (5, 7, "floorwood", 4), (6, 7, "floorwood", 4), (7, 7, "floorwood", 4),
        (8, 7, "yellow", 2),
        # Upward-sweeping 3/4 chipped blue front thickness beneath the left curl
        (2, 8, "blue", 0), (3, 8, "blue", 4), (4, 8, "blue", 4),
        (5, 8, "floorwood", 3), (6, 8, "floorwood", 4), (7, 8, "floorwood", 4),
        (2, 9, "blue", 0), (3, 9, "blue", 3), (4, 9, "blue", 4),
        (5, 9, "floorwood", 2), (6, 9, "blue", 5), (7, 9, "blue", 4),
        (3, 10, "blue", 0), (4, 10, "blue", 2), (5, 10, "blue", 3),
        (6, 10, "blue", 3), (7, 10, "blue", 3),
        (4, 11, "blue", 0), (5, 11, "blue", 0), (6, 11, "blue", 1), (7, 11, "blue", 2),
        (6, 12, "blue", 0), (7, 12, "blue", 0),
    ]
    for sx, sy, ramp, idx in left_scroll:
        px(img, sx, sy, col(ramp, idx))

    # 6. Right curling scroll end (mirror volute shaded for top-left lighting)
    right_scroll = [
        (41, 1, "wood", 0), (42, 1, "wood", 0), (43, 1, "wood", 0), (44, 1, "wood", 0),
        (40, 2, "wood", 0), (41, 2, "floorwood", 4), (42, 2, "floorwood", 4),
        (43, 2, "floorwood", 3), (44, 2, "floorwood", 3), (45, 2, "wood", 0),
        (39, 3, "wood", 0), (40, 3, "floorwood", 3), (41, 3, "yellow", 3),
        (42, 3, "floorwood", 1), (43, 3, "floorwood", 1), (44, 3, "floorwood", 3),
        (45, 3, "floorwood", 2), (46, 3, "wood", 0),
        (40, 4, "floorwood", 3), (41, 4, "floorwood", 1), (42, 4, "yellow", 4),
        (43, 4, "floorwood", 1), (44, 4, "yellow", 3), (45, 4, "floorwood", 2),
        (46, 4, "wood", 0),
        (40, 5, "floorwood", 2), (41, 5, "floorwood", 2), (42, 5, "floorwood", 2),
        (43, 5, "floorwood", 1), (44, 5, "yellow", 2), (45, 5, "floorwood", 2),
        (46, 5, "wood", 0),
        (39, 6, "yellow", 3), (40, 6, "floorwood", 3), (41, 6, "floorwood", 3),
        (42, 6, "floorwood", 2), (43, 6, "floorwood", 2), (44, 6, "floorwood", 2),
        (45, 6, "floorwood", 2), (46, 6, "wood", 0),
        (39, 7, "yellow", 2), (40, 7, "floorwood", 3), (41, 7, "floorwood", 3),
        (42, 7, "floorwood", 3), (43, 7, "floorwood", 2), (44, 7, "floorwood", 2),
        (45, 7, "wood", 0),
        # Upward-sweeping 3/4 chipped blue front thickness beneath the right curl
        (40, 8, "floorwood", 3), (41, 8, "floorwood", 3), (42, 8, "wood", 3),
        (43, 8, "blue", 3), (44, 8, "blue", 2), (45, 8, "blue", 0),
        (40, 9, "blue", 3), (41, 9, "blue", 4), (42, 9, "floorwood", 2),
        (43, 9, "blue", 2), (44, 9, "blue", 2), (45, 9, "blue", 0),
        (40, 10, "blue", 2), (41, 10, "blue", 2), (42, 10, "blue", 2),
        (43, 10, "blue", 1), (44, 10, "blue", 0),
        (40, 11, "blue", 1), (41, 11, "blue", 1), (42, 11, "blue", 0), (43, 11, "blue", 0),
        (40, 12, "blue", 0), (41, 12, "blue", 0),
    ]
    for sx, sy, ramp, idx in right_scroll:
        px(img, sx, sy, col(ramp, idx))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(163248)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-coastal-crate-of-fans", (32, 32), build_coastal_crate_of_fans()),
        ("fa-ferry-hat-hamper", (32, 32), build_ferry_hat_hamper()),
        ("fa-salvaged-ship-nameboard", (48, 16), build_salvaged_ship_nameboard()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()