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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def poly_mask(width, height, pts):
    m = Image.new("L", (width, height), 0)
    d = ImageDraw.Draw(m)
    d.polygon(pts, fill=255)
    coords = set()
    for y in range(height):
        for x in range(width):
            if m.getpixel((x, y)) > 0:
                coords.add((x, y))
    return coords


def boundary_4(coords):
    edge = set()
    for x, y in coords:
        if (
            (x - 1, y) not in coords
            or (x + 1, y) not in coords
            or (x, y - 1) not in coords
            or (x, y + 1) not in coords
        ):
            edge.add((x, y))
    return edge


def draw_beaver_gnawed_stump():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    c = RAMPS["cream"]
    w = RAMPS["wood"]
    s = RAMPS["soil"]
    _ = None

    c0, c1, c2, c3, c4, c5, c6 = c[0], c[1], c[2], c[3], c[4], c[5], c[6]
    w0, w1, w2, w3, w4, w5 = w[0], w[1], w[2], w[3], w[4], w[5]
    s0, s1 = s[0], s[1]

    grid = [
        [_, _, _, _,  _, _, _, _,  _, _, _, _,  _, _, _, _],
        [_, _, _, _,  _, _, c0, c0,  c0, c0, _, _,  _, _, _, _],
        [_, _, _, _,  _, c0, c6, c6,  c5, c3, c0, _,  _, _, _, _],
        [_, _, _, _,  c0, c6, c5, c4,  c5, c4, c2, c0,  _, _, _, _],
        [_, _, _, c0,  c6, c6, c4, c5,  c5, c3, c2, c1,  c0, _, _, _],
        [_, _, w0, c0,  c6, c5, c4, c5,  c4, c3, c2, c1,  c0, w0, _, _],
        [_, _, w0, w4,  c0, c5, c4, c4,  c3, c2, c1, c0,  w1, w0, _, _],
        [_, _, w0, w5,  w3, c0, c5, c4,  c3, c2, c0, w2,  w1, w0, _, _],
        [_, _, w0, w4,  w5, w3, c0, c0,  c0, c0, w2, w2,  w1, w0, _, _],
        [_, _, w0, w5,  w4, w3, w4, w3,  w2, w3, w1, w2,  w1, w0, _, _],
        [_, _, w0, w4,  w5, w2, w4, w3,  w2, w1, w2, w2,  w1, w0, _, _],
        [_, w0, w4, c0,  c0, w2, w4, w3,  w2, w1, c0, c0,  w2, w1, w0, _],
        [w0, w4, c0, c6,  c5, c0, w3, w2,  w1, c0, c5, c4,  c0, w2, w1, w0],
        [w0, s0, c0, c5,  c4, c3, c0, w2,  w0, c0, c4, c3,  c2, c0, w1, w0],
        [_, s0, s0, c0,  c0, c0, w0, w0,  s0, c0, c0, c0,  c0, s0, w0, _],
        [_, _, s0, s0,  s0, s0, s1, s0,  s0, s0, s0, s0,  s0, s0, _, _],
    ]

    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not None:
                put_px(img, x, y, col)

    return img


def draw_rhubarb_crown():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    f = RAMPS["foliage"]
    m = RAMPS["moss"]
    r = RAMPS["red"]
    p = RAMPS["pink"]
    mp = RAMPS["maple"]
    s = RAMPS["soil"]

    # 1. Ground contact shadow
    for x in range(9, 23):
        put_px(img, x, 28, s[0] if 11 <= x <= 20 else s[1])
    for x in range(8, 24):
        put_px(img, x, 29, s[0] if 10 <= x <= 21 else s[1])
    for x in range(10, 22):
        put_px(img, x, 30, s[0] if 12 <= x <= 19 else s[1])

    # 2. Deep plant core pocket behind the exposed stalks
    for y in range(15, 26):
        for x in range(11, 21):
            put_px(img, x, y, f[0] if y < 19 else mp[0])
    for y in range(16, 24):
        put_px(img, 13, y, mp[1])
        put_px(img, 18, y, r[0])

    # 3. Back-Left broad crinkled paddle leaf
    left_pts = [
        (12, 16), (8, 16), (4, 15), (2, 12), (1, 9), (1, 6),
        (3, 3), (6, 2), (10, 2), (13, 4), (14, 7), (14, 12),
    ]
    left_mask = poly_mask(32, 32, left_pts)
    left_edge = boundary_4(left_mask)
    left_inner = left_mask - left_edge

    for x, y in left_inner:
        if x + y < 13:
            col = f[4]
        elif x + y <= 19 and y < 14:
            col = f[3]
        else:
            col = f[2]
        put_px(img, x, y, col)

    left_crinkles = [
        (4, 4, f[6]), (5, 4, f[5]), (6, 4, f[5]), (5, 5, f[5]),
        (7, 5, f[2]), (7, 6, f[2]),
        (2, 7, f[6]), (3, 7, f[5]), (4, 7, f[5]), (3, 8, f[5]),
        (5, 8, f[2]), (4, 9, f[2]),
        (3, 11, f[5]), (4, 11, f[4]), (5, 11, f[4]), (4, 12, f[4]),
        (6, 12, f[1]), (5, 13, f[1]),
        (9, 3, f[6]), (9, 4, f[5]), (10, 4, f[5]), (10, 5, f[5]),
        (11, 6, f[2]), (12, 6, f[2]),
        (11, 8, f[4]), (12, 8, f[4]), (11, 9, f[4]),
        (12, 10, f[1]), (11, 11, f[1]),
    ]
    for x, y, col in left_crinkles:
        if (x, y) in left_inner:
            put_px(img, x, y, col)

    left_veins = [
        (11, 14, r[4]), (10, 13, p[3]), (9, 12, m[4]), (8, 11, m[4]),
        (7, 10, f[6]), (7, 9, f[6]), (6, 8, f[6]), (5, 7, f[6]), (5, 6, f[6]), (4, 5, f[6]),
        (7, 12, f[5]), (6, 13, f[5]), (5, 13, f[5]),
        (5, 10, f[5]), (4, 10, f[5]), (3, 10, f[5]),
        (4, 7, f[6]), (3, 6, f[6]),
        (9, 10, f[5]), (9, 8, f[5]), (10, 6, f[5]),
    ]
    for x, y, col in left_veins:
        if (x, y) in left_inner:
            put_px(img, x, y, col)

    for x, y in left_edge:
        put_px(img, x, y, f[0])

    # 4. Back-Right broad crinkled paddle leaf
    right_pts = [
        (19, 16), (17, 12), (17, 7), (18, 4), (21, 2), (25, 2),
        (28, 3), (30, 6), (30, 9), (29, 12), (27, 15), (23, 16),
    ]
    right_mask = poly_mask(32, 32, right_pts)
    right_edge = boundary_4(right_mask)
    right_inner = right_mask - right_edge

    for x, y in right_inner:
        if x - y < 14 and y < 10:
            col = f[4]
        elif y < 13 and x < 28:
            col = f[3]
        elif y >= 14 and x >= 26:
            col = f[1]
        else:
            col = f[2]
        put_px(img, x, y, col)

    right_crinkles = [
        (21, 3, f[6]), (20, 4, f[5]), (21, 4, f[5]), (20, 5, f[5]),
        (21, 6, f[2]), (22, 6, f[2]),
        (25, 4, f[5]), (26, 4, f[5]), (25, 5, f[4]),
        (26, 6, f[2]), (27, 6, f[2]),
        (19, 8, f[4]), (20, 8, f[4]), (20, 9, f[2]), (20, 10, f[2]),
        (27, 8, f[4]), (28, 8, f[4]), (28, 9, f[1]), (27, 10, f[1]),
        (25, 12, f[3]), (26, 12, f[3]), (26, 13, f[1]), (25, 14, f[1]),
    ]
    for x, y, col in right_crinkles:
        if (x, y) in right_inner:
            put_px(img, x, y, col)

    right_veins = [
        (20, 14, r[4]), (21, 13, p[3]), (22, 12, m[4]), (23, 11, m[4]),
        (24, 10, f[5]), (24, 9, f[5]), (25, 8, f[5]), (26, 7, f[5]), (26, 6, f[5]), (27, 5, f[5]),
        (22, 9, f[5]), (21, 8, f[5]), (21, 6, f[5]),
        (23, 7, f[5]), (23, 5, f[5]),
        (24, 13, f[4]), (25, 13, f[4]), (26, 13, f[4]),
        (26, 10, f[4]), (27, 10, f[4]), (28, 10, f[4]),
    ]
    for x, y, col in right_veins:
        if (x, y) in right_inner:
            put_px(img, x, y, col)

    for x, y in right_edge:
        put_px(img, x, y, f[0])

    # 5. Thick scarlet stalks clearly exposed beneath the raised front leaf
    # Left scarlet stalk
    for y in range(15, 26):
        if y <= 17:
            x0 = 8
        elif y <= 21:
            x0 = 9
        else:
            x0 = 10
        shades = [r[0], r[5], r[4], r[2], r[0]]
        if y == 15:
            shades = [r[0], r[4], r[3], r[2], r[0]]
        for dx, col in enumerate(shades):
            put_px(img, x0 + dx, y, col)

    # Right scarlet stalk
    for y in range(15, 26):
        if y <= 17:
            x0 = 19
        elif y <= 21:
            x0 = 18
        else:
            x0 = 17
        shades = [r[0], r[4], r[3], r[1], r[0]]
        for dx, col in enumerate(shades):
            put_px(img, x0 + dx, y, col)

    # Center-front hero scarlet stalk rising into the raised front leaf
    for y in range(17, 27):
        if y <= 18:
            shades = [r[0], r[2], r[2], r[1], r[1], r[0]]
        elif y == 19:
            shades = [r[0], r[4], r[3], r[2], r[1], r[0]]
        else:
            shades = [r[0], r[5], r[4], r[3], r[2], r[0]]
        for dx, col in enumerate(shades):
            put_px(img, 13 + dx, y, col)

    # 6. Tight scaly crown clasping the base of the stalks
    crown_pixels = [
        # Left clasping scale
        (10, 25, mp[0]), (11, 25, p[3]), (12, 25, mp[2]),
        (10, 26, mp[0]), (11, 26, mp[3]), (12, 26, mp[2]), (13, 26, mp[0]),
        (10, 27, s[0]), (11, 27, s[2]), (12, 27, mp[1]), (13, 27, mp[0]),
        (11, 28, s[0]), (12, 28, mp[0]), (13, 28, s[1]),
        # Right clasping scale
        (19, 25, p[2]), (20, 25, mp[2]), (21, 25, mp[0]),
        (18, 26, mp[0]), (19, 26, mp[2]), (20, 26, mp[1]), (21, 26, mp[0]),
        (18, 27, mp[0]), (19, 27, s[2]), (20, 27, s[1]), (21, 27, s[0]),
        (18, 28, s[1]), (19, 28, mp[0]), (20, 28, s[0]),
        # Center foreground crown sheath
        (15, 25, p[4]), (16, 25, p[2]),
        (13, 26, mp[0]), (14, 26, p[3]), (15, 26, mp[4]), (16, 26, mp[3]), (17, 26, mp[1]), (18, 26, mp[0]),
        (13, 27, mp[0]), (14, 27, mp[3]), (15, 27, s[3]), (16, 27, s[2]), (17, 27, mp[1]), (18, 27, mp[0]),
        (13, 28, s[0]), (14, 28, s[2]), (15, 28, s[2]), (16, 28, s[1]), (17, 28, mp[0]), (18, 28, s[0]),
        (14, 29, s[0]), (15, 29, mp[0]), (16, 29, mp[0]), (17, 29, s[0]),
    ]
    for x, y, col in crown_pixels:
        put_px(img, x, y, col)

    # 7. Raised front broad crinkled paddle leaf
    front_pts = [
        (15, 8), (12, 6), (9, 7), (7, 9), (7, 13), (9, 16),
        (12, 18), (15, 17), (16, 17), (19, 18), (22, 16),
        (24, 13), (24, 9), (22, 7), (19, 6), (16, 8),
    ]
    front_mask = poly_mask(32, 32, front_pts)
    front_edge = boundary_4(front_mask)
    front_inner = front_mask - front_edge

    # Drop shadow from raised front leaf onto back leaves
    for x, y in front_mask:
        for sx, sy in ((x, y + 1), (x + 1, y + 1), (x - 1, y)):
            if (sx, sy) not in front_mask and ((sx, sy) in left_inner or (sx, sy) in right_inner):
                put_px(img, sx, sy, f[1])

    for x, y in front_inner:
        if x <= 14 and y <= 11:
            col = f[5] if x + y <= 20 else f[4]
        elif x <= 16 and y <= 15:
            col = f[4]
        elif x >= 21 or y >= 16:
            col = f[2]
        else:
            col = f[3]
        put_px(img, x, y, col)

    front_crinkles = [
        (11, 7, f[6]), (10, 8, f[5]), (11, 8, f[5]), (10, 9, f[5]),
        (11, 10, f[2]), (12, 10, f[2]),
        (8, 11, f[6]), (9, 11, f[5]), (10, 11, f[5]), (9, 12, f[5]),
        (10, 13, f[2]), (11, 13, f[2]),
        (11, 15, f[4]), (12, 15, f[4]), (12, 16, f[2]), (13, 16, f[2]),
        (19, 8, f[5]), (20, 8, f[5]), (20, 9, f[2]), (21, 9, f[2]),
        (20, 11, f[4]), (21, 11, f[4]), (21, 12, f[1]), (22, 12, f[1]),
        (18, 15, f[4]), (19, 15, f[3]), (19, 16, f[1]), (20, 16, f[1]),
    ]
    for x, y, col in front_crinkles:
        if (x, y) in front_inner:
            put_px(img, x, y, col)

    front_veins = [
        (15, 9, r[5]), (16, 9, r[3]), (15, 10, p[3]), (16, 10, r[4]),
        (15, 11, m[5]), (16, 11, f[5]), (15, 12, f[6]), (16, 13, f[6]),
        (16, 14, f[5]), (16, 15, f[5]),
        (14, 10, f[6]), (13, 9, f[6]), (11, 9, f[6]), (9, 10, f[6]),
        (14, 12, f[5]), (12, 13, f[5]), (10, 14, f[5]),
        (15, 14, f[5]), (13, 16, f[5]),
        (17, 10, f[5]), (19, 9, f[5]), (21, 10, f[5]),
        (17, 12, f[4]), (19, 13, f[4]), (21, 14, f[4]),
        (17, 14, f[4]), (18, 16, f[4]),
    ]
    for x, y, col in front_veins:
        if (x, y) in front_inner:
            put_px(img, x, y, col)

    for x, y in front_edge:
        put_px(img, x, y, f[0])
    # Scarlet petiole crest peeking into the heart-notch of the raised front leaf
    put_px(img, 15, 8, r[0])
    put_px(img, 16, 8, r[0])

    return img


def draw_ammonite_outcrop():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kw = RAMPS["kawara"]
    cr = RAMPS["cream"]
    f = RAMPS["foliage"]
    s = RAMPS["soil"]

    # 1. Ground contact shadow
    for x in range(2, 30):
        put_px(img, x, 14, s[0])
    for x in range(4, 28):
        put_px(img, x, 15, f[0] if (x < 11 or x > 23) else s[0])

    # 2. Background flank turf banks where the shale wedge breaks through
    back_turf_left = poly_mask(32, 16, [(1, 13), (2, 10), (4, 9), (7, 8), (8, 13)])
    for x, y in back_turf_left:
        put_px(img, x, y, f[4] if y <= 10 else f[2])
    for x, y in boundary_4(back_turf_left):
        put_px(img, x, y, f[0])

    back_turf_right = poly_mask(32, 16, [(25, 13), (26, 9), (28, 9), (30, 11), (30, 13)])
    for x, y in back_turf_right:
        put_px(img, x, y, f[3] if y <= 10 else f[1])
    for x, y in boundary_4(back_turf_right):
        put_px(img, x, y, f[0])

    # 3. Low wedge of blue-gray shale: slanted front face + chipped flat top
    front_pts = [
        (3, 9), (5, 7), (10, 5), (26, 5), (28, 4),
        (28, 11), (26, 13), (5, 13), (3, 12),
    ]
    top_pts = [
        (3, 9), (5, 6), (8, 3), (11, 1), (14, 1), (15, 2),
        (16, 1), (21, 1), (22, 2), (23, 1), (26, 2), (28, 4),
        (25, 5), (24, 6), (22, 5), (10, 5), (7, 7),
    ]
    front_mask = poly_mask(32, 16, front_pts)
    top_mask = poly_mask(32, 16, top_pts)
    rock_mask = front_mask | top_mask
    rock_edge = boundary_4(rock_mask)

    # Slanted front face with fissile shale bedding strata
    for x, y in front_mask:
        strata = y + (28 - x) // 6
        if x >= 26:
            col = kw[1]
        elif x >= 22:
            col = kw[1] if strata % 3 == 0 else kw[2]
        else:
            if strata % 3 == 0:
                col = kw[2]
            elif strata % 3 == 1 and x < 19:
                col = kw[4]
            else:
                col = kw[3]
        put_px(img, x, y, col)

    # Chipped shale step ledges on front & right cleavage faces
    for x in range(6, 11):
        put_px(img, x, 9, kw[5])
        put_px(img, x, 10, kw[2])
    for x in range(25, 28):
        put_px(img, x, 8, kw[4])
        put_px(img, x, 9, kw[1])

    # Chipped flat top plane (tilted low wedge lit from top-left)
    for x, y in top_mask:
        if x + y < 15:
            col = kw[6]
        elif x < 23:
            col = kw[5]
        else:
            col = kw[4]
        put_px(img, x, y, col)

    # Shallow flake scars on the flat top plane
    for x in (9, 10, 11):
        put_px(img, x, 3, kw[4])
    put_px(img, 8, 4, kw[6])
    for x in (20, 21, 22):
        put_px(img, x, 3, kw[4])

    # Exterior shale outline
    for x, y in rock_edge:
        put_px(img, x, y, kw[0])

    # Crisp chipped front brow edge & under-brow shadow
    brow_highlights = [
        (5, 8, kw[6]), (6, 7, kw[7]), (7, 7, kw[7]), (8, 6, kw[7]),
        (9, 6, kw[7]), (10, 5, kw[7]), (11, 5, kw[6]),
        (23, 5, kw[6]), (24, 6, kw[5]), (25, 5, kw[7]), (26, 5, kw[5]),
    ]
    for x, y, col in brow_highlights:
        if (x, y) in rock_mask and (x, y) not in rock_edge:
            put_px(img, x, y, col)
            if (x, y + 1) in front_mask and (x, y + 1) not in rock_edge:
                put_px(img, x, y + 1, kw[2] if x < 22 else kw[1])

    # 4. Large cream spiral ammonite fossil standing proud of the slanted front face
    ammonite_stamp = [
        [-1, -1, -1, -1,  0,  0,  0,  0,  0,  0, -1, -1, -1],
        [-1, -1,  0,  0,  6,  6,  4,  6,  6,  4,  0, -1, -1],
        [-1,  0,  6,  5,  5,  4,  5,  5,  3,  5,  3,  0, -1],
        [ 0,  6,  5,  4,  1,  0,  0,  0,  1,  4,  4,  2,  0],
        [ 0,  4,  4,  0,  6,  6,  5,  4,  0,  3,  2,  0, -1],
        [ 0,  6,  5,  0,  5,  1,  0,  0,  1,  4,  3,  0, -1],
        [ 0,  5,  3,  1,  4,  4,  3,  4,  3,  2,  0,  0, -1],
        [-1,  0,  5,  4,  1,  0,  0,  0,  1,  0,  5,  4,  0],
        [-1,  0,  3,  5,  3,  5,  3,  4,  3,  5,  4,  3,  0],
        [-1, -1,  0,  0,  2,  3,  2,  3,  2,  3,  2,  1,  0],
        [-1, -1, -1, -1,  0,  0,  0,  0,  0,  0,  0,  0, -1],
    ]
    ox, oy = 11, 3
    ammonite_coords = set()
    for dy, row in enumerate(ammonite_stamp):
        for dx, idx in enumerate(row):
            if idx >= 0:
                ammonite_coords.add((ox + dx, oy + dy))

    # Relief cast shadow onto the slanted shale face to the bottom-right of the fossil
    for ax, ay in ammonite_coords:
        if (ax + 2, ay + 1) in rock_mask and (ax + 2, ay + 1) not in rock_edge:
            put_px(img, ax + 2, ay + 1, kw[1])
        if (ax + 1, ay + 1) in rock_mask:
            put_px(img, ax + 1, ay + 1, kw[0])

    for dy, row in enumerate(ammonite_stamp):
        for dx, idx in enumerate(row):
            if idx >= 0:
                put_px(img, ox + dx, oy + dy, cr[idx])

    # 5. Foreground torn turf & sod clumps breaking around the base of the outcrop
    turf_details = [
        # Left sod & grass tufts
        (2, 11, f[0]), (3, 10, f[0]), (5, 10, f[0]), (7, 11, f[0]), (9, 11, f[0]),
        (2, 12, f[0]), (3, 11, f[5]), (4, 11, f[0]), (5, 11, f[5]), (6, 11, f[0]),
        (7, 12, f[4]), (8, 12, f[0]), (9, 12, f[4]), (10, 12, f[0]),
        (2, 13, f[0]), (3, 12, f[4]), (4, 12, f[3]), (5, 12, f[4]), (6, 12, s[3]),
        (7, 13, f[3]), (8, 13, s[2]), (9, 13, f[3]), (10, 13, s[2]),
        (3, 13, f[2]), (4, 13, f[2]), (5, 13, s[2]), (6, 13, s[1]),
        (3, 14, f[0]), (4, 14, f[1]), (5, 14, s[1]), (6, 14, s[0]),
        (7, 14, f[1]), (8, 14, s[0]), (9, 14, f[1]), (10, 14, s[1]),
        # Low torn turf & soil lip along front center (keeping y <= 13 fossil clear)
        (11, 14, f[2]), (12, 14, f[3]), (13, 14, s[2]), (14, 14, s[1]),
        (15, 14, f[2]), (16, 14, f[1]), (17, 14, s[1]), (18, 14, s[2]),
        (19, 14, f[2]), (20, 14, f[3]), (21, 14, s[1]), (22, 14, f[2]), (23, 14, s[2]),
        # Right sod & grass tufts
        (25, 10, f[0]), (27, 9, f[0]), (29, 10, f[0]),
        (24, 12, f[0]), (25, 11, f[4]), (26, 11, f[0]), (27, 10, f[4]), (28, 10, f[0]), (29, 11, f[3]), (30, 11, f[0]),
        (24, 13, s[2]), (25, 12, f[3]), (26, 12, s[2]), (27, 11, f[3]), (28, 11, f[2]), (29, 12, f[2]), (30, 12, f[0]),
        (24, 14, s[1]), (25, 13, f[2]), (26, 13, f[1]), (27, 12, f[2]), (28, 12, f[1]), (29, 13, f[1]), (30, 13, f[0]),
        (25, 14, f[1]), (26, 14, s[0]), (27, 13, f[1]), (28, 13, f[1]), (27, 14, f[0]), (28, 14, s[0]), (29, 14, f[0]),
    ]
    for x, y, col in turf_details:
        put_px(img, x, y, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-beaver-gnawed-stump", (16, 16), draw_beaver_gnawed_stump()),
        ("fa-rhubarb-crown", (32, 32), draw_rhubarb_crown()),
        ("fa-ammonite-outcrop", (32, 16), draw_ammonite_outcrop()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()