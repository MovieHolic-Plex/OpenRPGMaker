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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {
    name: [hex_to_rgb(c) + (255,) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    hex_to_rgb(c)
    for shades in PALETTE_HEX.values()
    for c in shades
}


def C(ramp, idx):
    return PALETTE[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def put_points(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_willow_leaf_cradle():
    """32x16: A split chestnut burr sits between two long fallen willow leaves,
    its jagged gold rim framing one glossy brown nut at the front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sh0 = C("ink", 0)
    sh1 = C("soil", 0)
    m0, m1, m2, m3, m4, m5 = [C("moss", i) for i in range(6)]
    y0, y1, y2, y3, y4, y5 = [C("yellow", i) for i in range(6)]
    st4, st5 = C("straw", 4), C("straw", 5)
    n0, n1, n2, n3, n4, n5 = [C("floorwood", i) for i in range(6)]

    # 1. Ground contact shadows (opaque dark ramp pixels)
    hline(img, 3, 7, 12, sh1)
    hline(img, 6, 10, 11, sh0)
    hline(img, 11, 20, 13, sh0)
    hline(img, 10, 21, 14, sh1)
    hline(img, 13, 18, 14, sh0)
    hline(img, 21, 25, 12, sh0)
    hline(img, 23, 28, 13, sh1)

    # 2. Left long fallen willow leaf (lanceolate, 3/4 curled front edge)
    left_leaf_cols = {
        1: [(9, m0)],
        2: [(8, m0), (9, m4), (10, m0)],
        3: [(7, m0), (8, m4), (9, m3), (10, m1), (11, m0)],
        4: [(6, m0), (7, m4), (8, m5), (9, m3), (10, m1), (11, m0)],
        5: [(6, m0), (7, m4), (8, m5), (9, m2), (10, m1), (11, m0)],
        6: [(5, m0), (6, m4), (7, m5), (8, m3), (9, m2), (10, m1), (11, m0)],
        7: [(5, m0), (6, m4), (7, m5), (8, m3), (9, m2), (10, m0)],
        8: [(4, m0), (5, m4), (6, m5), (7, m3), (8, m2), (9, m1), (10, m0)],
        9: [(4, m0), (5, m3), (6, m4), (7, m3), (8, m2), (9, m1), (10, m0)],
        10: [(4, m0), (5, m3), (6, m4), (7, m2), (8, m1), (9, m0)],
        11: [(4, m0), (5, m2), (6, m3), (7, m1), (8, m0)],
        12: [(5, m0), (6, m2), (7, m1), (8, m0)],
    }
    for x, col in left_leaf_cols.items():
        for y, col_c in col:
            px(img, x, y, col_c)

    # 3. Right long fallen willow leaf (sweeping out to x=30)
    right_leaf_cols = {
        19: [(6, m0), (7, m2), (8, m1), (9, m0)],
        20: [(5, m0), (6, m2), (7, m3), (8, m2), (9, m1), (10, m0)],
        21: [(5, m0), (6, m3), (7, m4), (8, m2), (9, m1), (10, m0)],
        22: [(5, m0), (6, m4), (7, m5), (8, m3), (9, m2), (10, m1), (11, m0)],
        23: [(6, m0), (7, m4), (8, m5), (9, m3), (10, m1), (11, m0)],
        24: [(6, m0), (7, m4), (8, m5), (9, m3), (10, m2), (11, m1), (12, m0)],
        25: [(7, m0), (8, m4), (9, m5), (10, m3), (11, m1), (12, m0)],
        26: [(7, m0), (8, m3), (9, m4), (10, m2), (11, m1), (12, m0)],
        27: [(8, m0), (9, m3), (10, m4), (11, m1), (12, m0)],
        28: [(8, m0), (9, m3), (10, m2), (11, m1), (12, m0)],
        29: [(9, m0), (10, m3), (11, m1), (12, m0)],
        30: [(10, m0), (11, m0)],
    }
    for x, col in right_leaf_cols.items():
        for y, col_c in col:
            px(img, x, y, col_c)

    # 4. Split chestnut burr with jagged gold rim (center x=8..23, y=1..13)
    draw.polygon(
        [(11, 2), (20, 2), (22, 6), (21, 11), (19, 13), (12, 13), (10, 11), (9, 6)],
        fill=y2,
    )

    # Top jagged golden crown spikes & split notch
    put_points(img, [(11, 1), (12, 1), (14, 1), (15, 1), (17, 1), (18, 1), (20, 1)], y0)
    put_points(img, [(13, 2), (16, 2), (19, 2), (21, 2)], y0)
    put_points(img, [(11, 2), (14, 2)], y5)
    put_points(img, [(12, 2), (15, 2), (17, 2)], y4)
    put_points(img, [(18, 2), (20, 2)], y3)

    # Left jagged golden burr lobe
    left_burr = [
        (9, 3, y0), (10, 3, y5), (11, 3, y4),
        (8, 4, y0), (9, 4, y5), (10, 4, y4), (11, 4, y3),
        (9, 5, y0), (10, 5, y4), (11, 5, y3),
        (8, 6, y0), (9, 6, y5), (10, 6, y4), (11, 6, y5),
        (8, 7, y0), (9, 7, y4), (10, 7, y3), (11, 7, y4),
        (9, 8, y0), (10, 8, y3), (11, 8, y4),
        (8, 9, y0), (9, 9, y4), (10, 9, y3), (11, 9, y2),
        (9, 10, y0), (10, 10, y3), (11, 10, y4),
        (9, 11, y0), (10, 11, y2), (11, 11, y3), (12, 11, y4),
        (10, 12, y0), (11, 12, y2), (12, 12, y3), (13, 12, y2), (14, 12, y3),
        (11, 13, y0), (12, 13, y0), (13, 13, y0), (14, 13, y0),
    ]
    for x, y, col_c in left_burr:
        px(img, x, y, col_c)

    # Right jagged golden burr lobe (shaded darker on right/bottom)
    right_burr = [
        (20, 3, y3), (21, 3, y2), (22, 3, y0),
        (20, 4, y3), (21, 4, y3), (22, 4, y2), (23, 4, y0),
        (20, 5, y2), (21, 5, y2), (22, 5, y0),
        (20, 6, y4), (21, 6, y2), (22, 6, y3), (23, 6, y0),
        (20, 7, y3), (21, 7, y2), (22, 7, y1), (23, 7, y0),
        (20, 8, y3), (21, 8, y1), (22, 8, y0),
        (20, 9, y2), (21, 9, y2), (22, 9, y1), (23, 9, y0),
        (20, 10, y3), (21, 10, y1), (22, 10, y0),
        (19, 11, y3), (20, 11, y2), (21, 11, y1), (22, 11, y0),
        (17, 12, y2), (18, 12, y1), (19, 12, y2), (20, 12, y1), (21, 12, y0),
        (17, 13, y0), (18, 13, y0), (19, 13, y0), (20, 13, y0),
    ]
    for x, y, col_c in right_burr:
        px(img, x, y, col_c)

    # Inner split cavity lining behind top of nut
    hline(img, 12, 19, 3, y4)
    px(img, 15, 3, y2)
    px(img, 16, 3, y1)
    hline(img, 12, 19, 4, st4)
    px(img, 12, 4, y4)
    px(img, 13, 4, st5)
    px(img, 19, 4, y3)

    # 5. One glossy brown chestnut framed at the front (x=12..19, y=5..12)
    nut_rows = {
        5: [(14, n0), (15, n4), (16, n3), (17, n0)],
        6: [(13, n0), (14, n4), (15, n3), (16, n3), (17, n2), (18, n0)],
        7: [(12, n0), (13, n5), (14, n5), (15, n4), (16, n3), (17, n2), (18, n1), (19, n0)],
        8: [(12, n0), (13, n5), (14, n4), (15, n3), (16, n2), (17, n2), (18, n1), (19, n0)],
        9: [(12, n0), (13, n3), (14, n3), (15, n2), (16, n2), (17, n1), (18, n1), (19, n0)],
        10: [(12, n0), (13, n2), (14, n4), (15, n4), (16, n3), (17, n2), (18, n1), (19, n0)],
        11: [(13, n0), (14, n0), (15, n3), (16, n2), (17, n0), (18, n0)],
        12: [(15, n0), (16, n0)],
    }
    for y, row in nut_rows.items():
        for x, col_c in row:
            px(img, x, y, col_c)
    hline(img, 15, 16, 13, y0)

    return img


def draw_pearly_disc(img, cx, y_top):
    """Draws an 11x10 pearly silver-dollar seed disc in 3/4 view with white[0] outline."""
    p0, p1, p2, p3, p4, p5, p6 = [C("white", i) for i in range(7)]
    half_widths = [2, 3, 4, 5, 5, 5, 5, 4, 3, 2]

    for dy, hw in enumerate(half_widths):
        y = y_top + dy
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dy == 0 or dy == 9 or dx == -hw or dx == hw:
                px(img, x, y, p0)
            elif (dx == hw - 1 and dy >= 4) or (dy == 8 and dx >= 0):
                # Subtle 3/4 papery rim depth on right/bottom
                px(img, x, y, p1)
            else:
                light = (-dx) + (4.5 - dy)
                if light >= 4.5:
                    col = p5
                elif light >= 2.0:
                    col = p4
                elif light >= -1.0:
                    col = p3
                else:
                    col = p2
                px(img, x, y, col)

    # Pearlescent top-left specular crescent
    sheen = [
        (cx - 2, y_top + 2), (cx - 1, y_top + 2), (cx, y_top + 2),
        (cx - 3, y_top + 3), (cx - 2, y_top + 3),
        (cx - 3, y_top + 4),
    ]
    put_points(img, sheen, p6)
    put_points(img, [(cx - 1, y_top + 4), (cx, y_top + 4)], p5)

    # Subtle internal seed silhouettes visible through the translucent septum
    px(img, cx - 1, y_top + 5, p2)
    px(img, cx, y_top + 5, p1)
    px(img, cx + 1, y_top + 3, p2)
    px(img, cx + 2, y_top + 4, p2)


def draw_silver_dollar_stalk():
    """32x32: A forked brown stalk rises from two broad ground leaves and carries
    three large pearly seed discs with clear gaps between their round edges."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    sh0 = C("ink", 0)
    sh1 = C("soil", 0)
    f0, f1, f2, f3, f4, f5 = [C("foliage", i) for i in range(6)]
    w0, w1, w2, w3, w4, w5, _ = [C("wood", i) for i in range(7)]

    # 1. Ground contact shadows
    hline(img, 3, 13, 28, sh1)
    hline(img, 5, 14, 29, sh0)
    hline(img, 13, 18, 28, sh0)
    hline(img, 14, 17, 29, sh1)
    hline(img, 17, 27, 29, sh0)
    hline(img, 19, 28, 30, sh1)

    # 2. Left broad ground leaf (x=2..14, y=20..28) with 3/4 top plane & front droop edge
    hline(img, 6, 10, 20, f0)
    hline(img, 4, 5, 21, f0)
    hline(img, 6, 10, 21, f5)
    hline(img, 11, 12, 21, f0)

    px(img, 3, 22, f0)
    hline(img, 4, 8, 22, f5)
    hline(img, 9, 12, 22, f4)
    px(img, 13, 22, f0)

    px(img, 2, 23, f0)
    hline(img, 3, 11, 23, f4)
    px(img, 6, 23, f5)
    hline(img, 12, 13, 23, f3)
    px(img, 14, 23, f0)

    px(img, 2, 24, f0)
    hline(img, 3, 10, 24, f4)
    hline(img, 11, 13, 24, f3)
    for vx in (5, 7, 9, 11):
        px(img, vx, 24, f2)
    px(img, 14, 24, f0)

    px(img, 2, 25, f0)
    px(img, 3, 25, f1)
    hline(img, 4, 11, 25, f3)
    hline(img, 12, 13, 25, f2)
    px(img, 14, 25, f0)

    px(img, 3, 26, f0)
    hline(img, 4, 12, 26, f1)
    px(img, 13, 26, f2)
    px(img, 14, 26, f0)

    hline(img, 4, 5, 27, f0)
    hline(img, 6, 11, 27, f1)
    hline(img, 12, 13, 27, f0)
    hline(img, 6, 11, 28, f0)

    # 3. Right broad ground leaf (x=17..29, y=21..29)
    hline(img, 21, 25, 21, f0)
    hline(img, 19, 20, 22, f0)
    hline(img, 21, 24, 22, f4)
    px(img, 25, 22, f3)
    hline(img, 26, 27, 22, f0)

    px(img, 18, 23, f0)
    hline(img, 19, 23, 23, f4)
    hline(img, 20, 21, 23, f5)
    hline(img, 24, 27, 23, f3)
    px(img, 28, 23, f0)

    px(img, 17, 24, f0)
    hline(img, 18, 22, 24, f4)
    hline(img, 23, 27, 24, f3)
    px(img, 28, 24, f2)
    px(img, 29, 24, f0)

    px(img, 17, 25, f0)
    hline(img, 18, 26, 25, f3)
    for vx in (20, 22, 24, 26):
        px(img, vx, 25, f2)
    hline(img, 27, 28, 25, f2)
    px(img, 29, 25, f0)

    px(img, 17, 26, f0)
    hline(img, 18, 25, 26, f3)
    hline(img, 26, 28, 26, f2)
    px(img, 29, 26, f0)

    px(img, 17, 27, f0)
    px(img, 18, 27, f2)
    hline(img, 19, 27, 27, f1)
    px(img, 28, 27, f0)

    hline(img, 18, 19, 28, f0)
    hline(img, 20, 25, 28, f1)
    hline(img, 26, 27, 28, f0)
    hline(img, 20, 25, 29, f0)

    # 4. Forked brown stalk rising from between ground leaves
    hline(img, 14, 17, 27, w0)
    for y in range(18, 27):
        px(img, 14, y, w0)
        px(img, 15, y, w5 if 19 <= y <= 22 else w4)
        px(img, 16, y, w3 if y <= 19 else w2)
        px(img, 17, y, w0)

    # Center upper branch leading to Top Disc (attaches at x=15, y=10)
    for y in range(11, 18):
        px(img, 14, y, w0)
        px(img, 15, y, w4)
        px(img, 16, y, w2 if y >= 16 else w0)
    vline(img, 17, 16, 17, w0)

    # Left fork branch leading to Left Disc (attaches low at x=11, y=16..17)
    left_branch = [
        (13, 19, w0), (14, 19, w4),
        (12, 18, w0), (13, 18, w4), (14, 18, w3),
        (11, 17, w0), (12, 17, w5), (13, 17, w3), (14, 17, w0),
        (11, 16, w4), (12, 16, w0),
    ]
    for x, y, col_c in left_branch:
        px(img, x, y, col_c)

    # Right fork branch leading to Right Disc (attaches low at x=20, y=17..18)
    right_branch = [
        (17, 20, w2), (18, 20, w0),
        (17, 19, w3), (18, 19, w2), (19, 19, w0),
        (17, 18, w0), (18, 18, w4), (19, 18, w1), (20, 18, w0),
        (19, 17, w0), (20, 17, w3),
    ]
    for x, y, col_c in right_branch:
        px(img, x, y, col_c)

    # 5. Three large pearly seed discs (11x10 each) with clear multi-pixel gaps
    draw_pearly_disc(img, cx=15, y_top=1)   # Top disc:   x=10..20, y=1..10
    draw_pearly_disc(img, cx=6, y_top=10)   # Left disc:  x=1..11,  y=10..19
    draw_pearly_disc(img, cx=25, y_top=11)  # Right disc: x=20..30, y=11..20

    return img


def draw_fallen_banana_leaf():
    """48x16: A fallen banana leaf lies diagonally across the ground, its broad
    green blade split into three blunt flaps along one side of a thick yellow rib."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    sh0 = C("ink", 0)
    sh1 = C("soil", 0)
    f0, f1, f2, f3, f4, f5 = [C("foliage", i) for i in range(6)]
    y0, y1, y2, y3, y4, y5 = [C("yellow", i) for i in range(6)]

    def rib_bounds(x):
        if x <= 12:
            return (7, 9)
        if x <= 20:
            return (6, 8)
        if x <= 29:
            return (5, 7)
        if x <= 38:
            return (4, 6)
        if x <= 40:
            return (3, 5)
        if x <= 43:
            return (3, 4)
        return (3, 3)

    # 1. Ground contact shadows following the diagonal flaps & petiole
    px(img, 1, 11, sh1)
    px(img, 2, 12, sh1)
    hline(img, 3, 4, 12, sh0)
    px(img, 5, 11, sh0)
    px(img, 6, 13, sh1)
    px(img, 7, 14, sh1)
    hline(img, 8, 15, 15, sh0)
    px(img, 8, 15, sh1)
    px(img, 16, 14, sh1)
    px(img, 17, 13, sh1)

    hline(img, 21, 26, 14, sh0)
    px(img, 21, 14, sh1)
    hline(img, 27, 30, 13, sh0)
    px(img, 31, 11, sh1)

    hline(img, 35, 39, 12, sh0)
    px(img, 35, 12, sh1)
    hline(img, 40, 42, 11, sh1)
    px(img, 43, 9, sh1)
    hline(img, 44, 45, 6, sh1)

    # 2. Intact back/upper green blade above the diagonal yellow rib (x=6..46)
    for x in range(6, 44):
        rt, _ = rib_bounds(x)
        if x <= 7:
            bt = 5
        elif x <= 12:
            bt = 3
        elif x <= 20:
            bt = 2
        elif x <= 40:
            bt = 1
        else:
            bt = 2

        px(img, x, bt, f0)
        if x == 6:
            vline(img, 6, bt, rt - 1, f0)
            continue

        for y in range(bt + 1, rt):
            # Parallel banana-leaf lateral veins leaning up-left from rib
            vein = (x + y) % 4
            if y == bt + 1 and x <= 34:
                col = f5 if vein in (0, 1) else f4
            elif vein == 0:
                col = f5
            elif vein == 2:
                col = f2 if x > 28 else f3
            else:
                col = f4 if x <= 26 else f3
            px(img, x, y, col)

    # Leaf apex tip (x=44..46)
    tip_pixels = [
        (44, 2, f0), (44, 4, f3), (44, 5, f0),
        (45, 2, f0), (45, 3, f4), (45, 4, f1), (45, 5, f0),
        (46, 3, f0), (46, 4, f0),
    ]
    for x, y, col_c in tip_pixels:
        px(img, x, y, col_c)

    # 3. Three blunt green flaps along the front/lower side of the rib
    def fill_flap_interior(x, y_top, y_bot):
        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                px(img, x, y, f0)
            elif y == y_bot - 1:
                px(img, x, y, f1)
            else:
                # Diagonal parallel lateral veins slanting down-right from rib
                vein = (x - y) % 4
                if vein == 0:
                    col = f5
                elif vein == 1:
                    col = f4
                elif vein == 2:
                    col = f2
                else:
                    col = f3
                if y == y_top:
                    # Subtle shadow cast immediately below the raised thick rib
                    col = f2 if vein == 2 else f3
                px(img, x, y, col)

    # Flap 1 (left-front blunt flap: x=6..17, open 2px tear at x=17..19)
    vline(img, 6, 10, 12, f0)
    fill_flap_interior(7, 10, 13)
    for x in range(8, 16):
        _, rb = rib_bounds(x)
        fill_flap_interior(x, rb + 1, 14)
    px(img, 16, 9, f0)
    px(img, 16, 10, f0)
    px(img, 16, 11, f2)
    px(img, 16, 12, f1)
    px(img, 16, 13, f0)
    px(img, 17, 11, f0)
    px(img, 17, 12, f0)

    # Flap 2 (middle-front blunt flap: x=19..31, open 2px tear at x=31..33)
    px(img, 19, 9, f0)
    px(img, 19, 10, f0)
    px(img, 20, 9, f3)
    px(img, 20, 10, f2)
    px(img, 20, 11, f0)
    px(img, 20, 12, f0)
    for x in range(21, 27):
        _, rb = rib_bounds(x)
        fill_flap_interior(x, rb + 1, 13)
    for x in range(27, 30):
        _, rb = rib_bounds(x)
        fill_flap_interior(x, rb + 1, 12)
    px(img, 30, 7, f0)
    px(img, 30, 8, f0)
    px(img, 30, 9, f2)
    px(img, 30, 10, f1)
    px(img, 30, 11, f0)
    px(img, 31, 9, f0)
    px(img, 31, 10, f0)

    # Flap 3 (right-front blunt flap: x=33..43)
    px(img, 33, 7, f0)
    px(img, 33, 8, f0)
    px(img, 34, 7, f3)
    px(img, 34, 8, f2)
    px(img, 34, 9, f0)
    px(img, 34, 10, f0)
    for x in range(35, 40):
        _, rb = rib_bounds(x)
        fill_flap_interior(x, rb + 1, 11)
    for x in range(40, 42):
        _, rb = rib_bounds(x)
        fill_flap_interior(x, rb + 1, 10)
    px(img, 42, 5, f3)
    px(img, 42, 6, f3)
    px(img, 42, 7, f2)
    px(img, 42, 8, f1)
    px(img, 42, 9, f0)
    px(img, 43, 5, f2)
    vline(img, 43, 6, 8, f0)

    # 4. Thick yellow rib & cut petiole stub running diagonally (x=1..44)
    petiole = [
        (1, 9, y0), (1, 10, y0),
        (2, 8, y0), (2, 9, y5), (2, 10, y3), (2, 11, y0),
        (3, 8, y0), (3, 9, y5), (3, 10, y2), (3, 11, y0),
        (4, 7, y0), (4, 8, y4), (4, 9, y3), (4, 10, y1), (4, 11, y0),
        (5, 7, y0), (5, 8, y5), (5, 9, y2), (5, 10, y0),
    ]
    for x, y, col_c in petiole:
        px(img, x, y, col_c)

    for x in range(6, 45):
        rt, rb = rib_bounds(x)
        if rb - rt == 2:
            # 3px thick raised midrib: lit top plane, rounded front face, yellow[0] lower border
            top_col = y5 if x <= 24 else y4
            mid_col = y3 if x <= 22 else (y2 if x <= 35 else y1)
            px(img, x, rt, top_col)
            px(img, x, rt + 1, mid_col)
            px(img, x, rb, y0)
        elif rb - rt == 1:
            px(img, x, rt, y3)
            px(img, x, rb, y0)
        else:
            px(img, x, rt, y2)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-willow-leaf-cradle", (32, 16), draw_willow_leaf_cradle),
        ("fa-wild-silver-dollar-stalk", (32, 32), draw_silver_dollar_stalk),
        ("fa-wild-fallen-banana-leaf", (48, 16), draw_fallen_banana_leaf),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()