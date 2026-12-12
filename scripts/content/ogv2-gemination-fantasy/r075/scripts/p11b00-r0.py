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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RGBA_PALETTE = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for cols in RGBA_PALETTE.values() for rgba in cols}


def col(ramp, idx):
    return RGBA_PALETTE[ramp][idx]


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hspan(img, y, x0, x1, rgba):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def draw_saddle_base_elixir_flask():
    """Draw 32x32 teal glass round potion flask in a curved leather saddle stand."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the saddle stand
    hspan(img, 30, 7, 24, col("pavement", 0))
    hspan(img, 29, 5, 26, col("pavement", 0))
    hspan(img, 29, 7, 24, col("ink", 0))
    hspan(img, 28, 6, 25, col("ink", 0))

    # 2. Round bulbous teal glass flask body (20x18 smooth pixel circle)
    bulb_spans = {
        9: (12, 19),
        10: (10, 21),
        11: (9, 22),
        12: (8, 23),
        13: (7, 24),
        14: (7, 24),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
        25: (10, 21),
        26: (12, 19),
    }
    bulb_set = {(x, y) for y, (xl, xr) in bulb_spans.items() for x in range(xl, xr + 1)}
    neck_join = {(x, y) for y in range(7, 10) for x in range(12, 20)}
    full_glass = bulb_set | neck_join

    outline_set = set()
    for x, y in bulb_set:
        if any((nx, ny) not in full_glass for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            outline_set.add((x, y))

    wall_set = set()
    for x, y in bulb_set - outline_set:
        if any((nx, ny) in outline_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            wall_set.add((x, y))

    # Paint bulb interior, glass wall, and outline
    for x, y in sorted(bulb_set, key=lambda p: (p[1], p[0])):
        if (x, y) in outline_set:
            if x + y < 31:
                put_px(img, x, y, col("teal", 1))
            elif x + y > 37:
                put_px(img, x, y, col("glass", 0))
            else:
                put_px(img, x, y, col("teal", 0))
        elif (x, y) in wall_set:
            if y <= 14:
                if x <= 12:
                    put_px(img, x, y, col("glass", 5))
                elif x <= 17:
                    put_px(img, x, y, col("glass", 3))
                else:
                    put_px(img, x, y, col("glass", 2))
            else:
                if x <= 10:
                    put_px(img, x, y, col("glass", 4))
                elif x >= 21:
                    put_px(img, x, y, col("teal", 1))
                else:
                    put_px(img, x, y, col("teal", 2))
        else:
            # Interior cavity: upper empty teal glass dome vs 3/4 glowing liquid
            # 3/4 top-down meniscus ellipse centered at (15.5, 15.3)
            ell = ((x - 15.5) / 7.2) ** 2 + ((y - 15.3) / 1.85) ** 2
            if ell <= 1.0:
                # Top plane of glowing elixir visible through clear teal glass
                if y == 14:
                    put_px(img, x, y, col("glass", 6) if x <= 16 else col("teal", 4))
                elif y >= 16 and ((x - 15.5) / 6.8) ** 2 + ((y - 15.1) / 1.4) ** 2 > 0.85:
                    put_px(img, x, y, col("glass", 6) if x <= 16 else col("teal", 5))
                else:
                    if 12 <= x <= 16 and y == 15:
                        put_px(img, x, y, col("coolwhite", 5))
                    elif x <= 19:
                        put_px(img, x, y, col("teal", 5))
                    else:
                        put_px(img, x, y, col("teal", 4))
            elif y < 15:
                # Translucent upper glass headspace
                if x <= 13:
                    put_px(img, x, y, col("glass", 4))
                elif x <= 17:
                    put_px(img, x, y, col("glass", 3))
                elif x <= 20:
                    put_px(img, x, y, col("glass", 2))
                else:
                    put_px(img, x, y, col("glass", 1))
            else:
                # Glowing liquid volume below meniscus
                d = math.hypot(x - 13.2, y - 18.8)
                if d < 2.9:
                    put_px(img, x, y, col("teal", 5))
                elif d < 5.6:
                    put_px(img, x, y, col("teal", 4))
                elif d < 8.3:
                    put_px(img, x, y, col("teal", 3))
                else:
                    put_px(img, x, y, col("teal", 2))

    # Subsurface bounce light & effervescent potion bubbles inside liquid
    for bx, by in ((19, 22), (20, 21), (20, 22)):
        put_px(img, bx, by, col("teal", 3))
    for bx, by in ((12, 21), (16, 18)):
        put_px(img, bx, by, col("coolwhite", 5))
    for bx, by in ((15, 22), (18, 19), (11, 18)):
        put_px(img, bx, by, col("teal", 5))
    # Crisp front meniscus highlight arc
    for mx in range(10, 18):
        put_px(img, mx, 17, col("glass", 6) if mx <= 15 else col("teal", 5))

    # Top-left curved glass specular reflection on sphere
    for gx, gy in ((10, 12), (9, 13), (8, 14), (8, 15)):
        put_px(img, gx, gy, col("coolwhite", 5))
    for gx, gy in ((11, 11), (10, 13), (9, 14), (8, 16), (8, 17), (9, 19)):
        put_px(img, gx, gy, col("glass", 6))

    # 3. Narrow cylindrical glass neck (y=7..10, x=12..19)
    for ny in (8, 9, 10):
        put_px(img, 12, ny, col("teal", 1))
        put_px(img, 19, ny, col("glass", 0))
    # Bottom of cork visible inside upper neck at y=8
    put_px(img, 13, 8, col("glass", 5))
    put_px(img, 14, 8, col("cedar", 3))
    put_px(img, 15, 8, col("cedar", 2))
    put_px(img, 16, 8, col("wood", 3))
    put_px(img, 17, 8, col("wood", 2))
    put_px(img, 18, 8, col("glass", 1))
    # Translucent glass neck column y=9..10
    for ny in (9, 10):
        put_px(img, 13, ny, col("glass", 5))
        put_px(img, 14, ny, col("glass", 4))
        put_px(img, 15, ny, col("glass", 3))
        put_px(img, 16, ny, col("glass", 3))
        put_px(img, 17, ny, col("glass", 2))
        put_px(img, 18, ny, col("glass", 1))

    # 4. Flared 3/4 glass mouth collar (y=5..7, x=11..20)
    put_px(img, 11, 5, col("teal", 1))
    put_px(img, 12, 5, col("glass", 5))
    put_px(img, 19, 5, col("glass", 2))
    put_px(img, 20, 5, col("glass", 0))

    glass_lip_y6 = [
        (11, col("teal", 1)),
        (12, col("coolwhite", 5)),
        (13, col("coolwhite", 5)),
        (14, col("glass", 6)),
        (15, col("glass", 5)),
        (16, col("glass", 4)),
        (17, col("glass", 4)),
        (18, col("glass", 3)),
        (19, col("glass", 2)),
        (20, col("glass", 0)),
    ]
    for lx, lcol in glass_lip_y6:
        put_px(img, lx, 6, lcol)

    glass_lip_y7 = [
        (11, col("teal", 0)),
        (12, col("glass", 4)),
        (13, col("glass", 3)),
        (14, col("glass", 3)),
        (15, col("glass", 2)),
        (16, col("teal", 1)),
        (17, col("teal", 1)),
        (18, col("glass", 1)),
        (19, col("glass", 1)),
        (20, col("glass", 0)),
    ]
    for lx, lcol in glass_lip_y7:
        put_px(img, lx, 7, lcol)

    # 5. Cork stopper in 3/4 view (y=1..5, x=13..18)
    put_px(img, 14, 1, col("cedar", 1))
    put_px(img, 15, 1, col("cedar", 1))
    put_px(img, 16, 1, col("cedar", 0))
    put_px(img, 17, 1, col("cedar", 0))

    cork_rows = {
        2: [col("cedar", 1), col("cedar", 6), col("cedar", 6), col("cedar", 5), col("cedar", 4), col("cedar", 0)],
        3: [col("cedar", 0), col("cedar", 5), col("cedar", 6), col("cedar", 5), col("cedar", 4), col("cedar", 0)],
        4: [col("cedar", 0), col("cedar", 5), col("cedar", 4), col("cedar", 2), col("cedar", 3), col("cedar", 0)],
        5: [col("cedar", 1), col("cedar", 4), col("cedar", 3), col("cedar", 3), col("cedar", 2), col("cedar", 0)],
    }
    for cy, crows in cork_rows.items():
        for i, ccol in enumerate(crows):
            put_px(img, 13 + i, cy, ccol)

    # 6. Curved leather saddle-shaped cradle stand (y=20..29, x=5..26)
    saddle_cols = {
        5: (23, 28),
        6: (20, 29),
        7: (20, 29),
        8: (21, 29),
        9: (22, 29),
        10: (23, 29),
        11: (24, 29),
        12: (24, 28),
        13: (25, 27),
        14: (25, 27),
        15: (25, 27),
        16: (25, 27),
        17: (25, 27),
        18: (25, 27),
        19: (24, 28),
        20: (24, 29),
        21: (23, 29),
        22: (22, 29),
        23: (21, 29),
        24: (20, 29),
        25: (20, 29),
        26: (23, 28),
    }
    saddle_set = {(x, y) for x, (yt, yb) in saddle_cols.items() for y in range(yt, yb + 1)}

    # Subtle dark glass seating shadow right above the leather cradle rim
    for sx in range(8, 24):
        yt = saddle_cols[sx][0]
        if (sx, yt - 1) in bulb_set:
            put_px(img, sx, yt - 1, col("teal", 1) if sx <= 15 else col("teal", 0))

    for sx, (yt, yb) in saddle_cols.items():
        for sy in range(yt, yb + 1):
            is_left_outer = (sx - 1, sy) not in saddle_set
            is_right_outer = (sx + 1, sy) not in saddle_set
            is_bottom = sy == yb
            is_top = sy == yt

            if sx in (5, 26) or is_bottom:
                put_px(img, sx, sy, col("cha", 0))
            elif is_top:
                # 3/4 top beveled leather rim cupping the round flask
                if sx <= 10:
                    put_px(img, sx, sy, col("cha", 6))
                elif sx <= 17:
                    put_px(img, sx, sy, col("cha", 5))
                elif sx <= 23:
                    put_px(img, sx, sy, col("cha", 4))
                else:
                    put_px(img, sx, sy, col("cha", 3))
            elif (sx < 13 and is_left_outer) or (sx > 18 and is_right_outer):
                put_px(img, sx, sy, col("cha", 1) if sx < 13 else col("cha", 0))
            elif (sx == 12 and sy == 28) or (sx == 19 and sy == 28):
                put_px(img, sx, sy, col("cha", 0))
            else:
                # Shaded curved leather stand body (top-left light -> right/bottom dark)
                if sx <= 9:
                    put_px(img, sx, sy, col("cha", 5) if sy <= 24 else col("cha", 4))
                elif sx <= 12:
                    put_px(img, sx, sy, col("cha", 4) if sy <= 26 else col("cha", 3))
                elif sx <= 15:
                    put_px(img, sx, sy, col("cha", 3))
                elif sx <= 19:
                    put_px(img, sx, sy, col("cha", 2))
                elif sx <= 22:
                    put_px(img, sx, sy, col("cha", 2) if sy <= 25 else col("cha", 1))
                else:
                    put_px(img, sx, sy, col("cha", 1))

    # Flat heel pad edge catchlights & small brass studs on leather wings
    for hx in range(7, 11):
        put_px(img, hx, 28, col("cha", 4))
    for hx in range(21, 25):
        put_px(img, hx, 28, col("cha", 2))

    put_px(img, 8, 24, col("yellow", 4))
    put_px(img, 8, 25, col("yellow", 1))
    put_px(img, 23, 24, col("yellow", 3))
    put_px(img, 23, 25, col("yellow", 0))

    return img


def draw_safflower_dye_bale():
    """Draw 32x16 3/4 boxy burlap bale tied with rope, open top overflowing with safflower petals."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the bale
    hspan(img, 15, 4, 27, col("pavement", 0))
    hspan(img, 15, 6, 25, col("ink", 0))
    put_px(img, 3, 14, col("pavement", 0))
    put_px(img, 28, 14, col("pavement", 0))

    # 2. Boxy 3/4 burlap bale body (front face x=3..22, shaded right 3/4 face x=23..28)
    bale_spans = {
        4: (4, 27),
        5: (3, 28),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (3, 28),  # 1px side indentation where horizontal rope cinches the bale
        11: (2, 29),
        12: (2, 29),
        13: (3, 28),
        14: (4, 27),
    }

    for y, (xl, xr) in bale_spans.items():
        for x in range(xl, xr + 1):
            if y == 14 or x == xl or x == xr:
                # Burlap material outline (darkest shades of burlap/straw/cha ramps)
                put_px(img, x, y, col("cha", 0) if (x >= 24 and y >= 11) else col("straw", 0))
            elif y <= 6:
                # Rolled upper burlap sack collar framing the open mouth
                if x <= 10:
                    put_px(img, x, y, col("straw", 5) if (x + y) % 2 == 0 else col("straw", 4))
                elif x <= 21:
                    put_px(img, x, y, col("straw", 4) if y == 6 else col("straw", 3))
                elif x == 22:
                    put_px(img, x, y, col("straw", 4))
                else:
                    put_px(img, x, y, col("straw", 2) if y == 6 else col("straw", 1))
            elif y == 7:
                # Shadow crease directly beneath the rolled open burlap lip
                put_px(img, x, y, col("straw", 1) if x <= 22 else col("straw", 0))
            else:
                # Woven burlap front face (x < 22), 3/4 corner ridge (x == 22), right face (x >= 23)
                if x < 22:
                    if y == 13:
                        put_px(img, x, y, col("straw", 2) if x % 2 == 0 else col("straw", 1))
                    elif x <= 9 and y <= 9 and (x + y) % 2 == 0:
                        put_px(img, x, y, col("straw", 4))
                    elif (x + y) % 2 == 0:
                        put_px(img, x, y, col("straw", 3))
                    else:
                        put_px(img, x, y, col("straw", 2))
                elif x == 22:
                    put_px(img, x, y, col("straw", 3) if y <= 9 else col("straw", 2))
                else:
                    if y >= 12 and (x + y) % 2 == 1:
                        put_px(img, x, y, col("straw", 0))
                    elif y <= 9 and (x + y) % 3 == 0:
                        put_px(img, x, y, col("straw", 2))
                    else:
                        put_px(img, x, y, col("straw", 1))

    # 3. Twisted hemp rope harness tying the burlap bale (vertical straps + horizontal belly cord)
    for rx in (7, 17):
        for y in range(6, 14):
            if y % 2 == 0:
                c_left = col("cream", 6) if rx == 7 else col("cream", 5)
                c_right = col("cream", 3)
            else:
                c_left = col("cream", 4)
                c_right = col("cream", 2)
            put_px(img, rx, y, c_left)
            put_px(img, rx + 1, y, c_right)
            if y in (8, 9, 12, 13):
                put_px(img, rx + 2, y, col("straw", 1))

    # Horizontal twisted rope across y=10..11 + drop shadow at y=12
    put_px(img, 3, 10, col("cream", 0))
    put_px(img, 28, 10, col("cream", 0))
    for x in range(4, 28):
        if x <= 22:
            put_px(img, x, 10, col("cream", 6) if x % 2 == 0 else col("cream", 4))
            put_px(img, x, 11, col("cream", 2) if x % 2 == 0 else col("cream", 4))
            if x not in (7, 8, 17, 18):
                put_px(img, x, 12, col("straw", 1))
        else:
            put_px(img, x, 10, col("cream", 3) if x % 2 == 0 else col("cream", 2))
            put_px(img, x, 11, col("cream", 2) if x % 2 == 0 else col("cream", 1))
            put_px(img, x, 12, col("straw", 0))

    # Crisp rope knots where straps cross
    put_px(img, 7, 10, col("white", 6))
    put_px(img, 8, 10, col("cream", 5))
    put_px(img, 7, 11, col("cream", 4))
    put_px(img, 8, 11, col("cream", 1))

    put_px(img, 17, 10, col("cream", 6))
    put_px(img, 18, 10, col("cream", 4))
    put_px(img, 17, 11, col("cream", 3))
    put_px(img, 18, 11, col("cream", 1))

    # 4. Wide open top overflowing with bright orange-red safflower petals (y=1..7, x=5..26)
    # Bumpy flower-mound top outline in darkest shades of orange/red ramps
    for ox in range(8, 13):
        put_px(img, ox, 1, col("orange", 0))
    for ox in range(14, 19):
        put_px(img, ox, 1, col("orange", 0) if ox <= 16 else col("red", 0))
    for ox in range(20, 24):
        put_px(img, ox, 1, col("red", 0))

    put_px(img, 6, 2, col("orange", 0))
    put_px(img, 7, 2, col("orange", 0))
    put_px(img, 13, 2, col("red", 1))
    put_px(img, 19, 2, col("red", 1))
    put_px(img, 24, 2, col("red", 0))
    put_px(img, 25, 2, col("red", 0))

    put_px(img, 5, 3, col("orange", 0))
    put_px(img, 26, 3, col("red", 0))
    put_px(img, 5, 4, col("orange", 1))
    put_px(img, 26, 4, col("red", 0))

    # Base bed of packed bright orange-red petals inside open sack mouth
    for py in range(2, 6):
        xl, xr = (8, 23) if py == 2 else (6, 25)
        for px_x in range(xl, xr + 1):
            if (px_x, py) in ((13, 2), (19, 2)):
                continue
            if px_x <= 15:
                put_px(img, px_x, py, col("orange", 3) if (px_x + py) % 2 == 0 else col("red", 4))
            else:
                put_px(img, px_x, py, col("red", 3) if (px_x + py) % 2 == 0 else col("orange", 2))

    # Sculpted saffron-gold, fiery orange, and crimson safflower tufts + green calyx flecks
    tuft_pixels = [
        # Upper-left blossom tuft
        (8, 2, col("orange", 5)), (9, 2, col("yellow", 4)), (10, 2, col("orange", 5)), (11, 2, col("orange", 4)),
        (7, 3, col("orange", 4)), (8, 3, col("orange", 4)), (9, 3, col("red", 4)), (10, 3, col("orange", 3)),
        (11, 3, col("red", 3)), (12, 3, col("red", 1)),
        (6, 4, col("orange", 3)), (7, 4, col("orange", 4)), (8, 4, col("red", 4)), (9, 4, col("red", 2)),
        # Upper-center peak tuft
        (14, 2, col("orange", 4)), (15, 2, col("orange", 5)), (16, 2, col("yellow", 4)), (17, 2, col("orange", 4)),
        (18, 2, col("red", 4)),
        (13, 3, col("orange", 3)), (14, 3, col("orange", 4)), (15, 3, col("red", 4)), (16, 3, col("orange", 3)),
        (17, 3, col("red", 3)), (18, 3, col("red", 2)), (19, 3, col("red", 1)),
        (14, 4, col("red", 3)), (15, 4, col("orange", 4)), (16, 4, col("red", 4)), (17, 4, col("red", 2)),
        # Upper-right blossom tuft
        (20, 2, col("orange", 4)), (21, 2, col("orange", 5)), (22, 2, col("orange", 3)), (23, 2, col("red", 4)),
        (20, 3, col("orange", 3)), (21, 3, col("red", 4)), (22, 3, col("red", 3)), (23, 3, col("red", 3)),
        (24, 3, col("red", 2)), (25, 3, col("red", 1)),
        (19, 4, col("orange", 3)), (20, 4, col("orange", 4)), (21, 4, col("red", 3)), (22, 4, col("red", 2)),
        (23, 4, col("red", 2)), (24, 4, col("red", 1)), (25, 4, col("red", 1)),
        # Front mouth row & small green safflower calyx leaves
        (6, 5, col("red", 2)), (7, 5, col("foliage", 4)), (8, 5, col("foliage", 2)), (9, 5, col("red", 3)),
        (14, 5, col("foliage", 3)), (15, 5, col("red", 2)), (16, 5, col("red", 3)), (17, 5, col("red", 2)),
        (18, 5, col("foliage", 3)), (19, 5, col("foliage", 1)), (23, 5, col("red", 2)), (24, 5, col("red", 1)),
        (25, 5, col("red", 1)),
        # Overflowing petal cluster 1 spilling over front burlap rim (x=10..13, y=5..7)
        (10, 5, col("orange", 4)), (11, 5, col("orange", 5)), (12, 5, col("red", 4)), (13, 5, col("red", 3)),
        (10, 6, col("red", 2)), (11, 6, col("orange", 4)), (12, 6, col("red", 3)), (13, 6, col("red", 1)),
        (11, 7, col("red", 2)), (12, 7, col("red", 1)),
        (11, 8, col("straw", 0)), (12, 8, col("straw", 0)),
        # Overflowing petal cluster 2 spilling over front-right burlap rim (x=20..22, y=5..7)
        (20, 5, col("orange", 4)), (21, 5, col("red", 4)), (22, 5, col("red", 3)),
        (20, 6, col("orange", 3)), (21, 6, col("red", 3)), (22, 6, col("red", 1)),
        (20, 7, col("red", 1)), (21, 7, col("red", 0)),
        (20, 8, col("straw", 0)),
    ]
    for tx, ty, tcol in tuft_pixels:
        put_px(img, tx, ty, tcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at pixel index {idx}")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saddle-base-elixir-flask", (32, 32), draw_saddle_base_elixir_flask()),
        ("fa-safflower-dye-bale", (32, 16), draw_safflower_dye_bale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()