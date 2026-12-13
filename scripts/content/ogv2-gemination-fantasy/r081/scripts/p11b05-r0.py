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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_hollow_reed_fan():
    """32x16 strict 3/4 top-down upright snapped hollow bamboo stalk in soil with pointed leaves."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    earth = PAL["earth"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    grn = PAL["green"]
    straw = PAL["straw"]
    dwood = PAL["darkwood"]

    # 1. Little mound of soil in 3/4 top-down view (y=11..15, x=3..28)
    soil_spans = {
        11: (8, 23),
        12: (5, 26),
        13: (3, 28),
        14: (4, 27),
        15: (7, 24),
    }
    for y, (x0, x1) in soil_spans.items():
        for x in range(x0, x1 + 1):
            is_left_right = (x == x0 or x == x1)
            is_bottom = (y == 15) or (y == 14 and (x < 7 or x > 24)) or (y == 13 and (x < 4 or x > 27))
            is_top = (y == 11) or (y == 12 and (x < 8 or x > 23)) or (y == 13 and (x < 5 or x > 26))

            if is_bottom or is_left_right:
                c = soil[0]
            elif is_top:
                c = soil[1] if x < 16 else soil[0]
            else:
                # Top-left lit earthy mound gradient
                if x < 11 and y <= 13:
                    c = earth[4]
                elif x < 14 and y <= 13:
                    c = soil[4]
                elif x > 20 or y == 14:
                    c = soil[2]
                else:
                    c = soil[3]
            put(img, x, y, c)

    # Soil clod highlights & contact shadow to the right/underneath the upright stalk
    for px_x, px_y, col in [
        (7, 12, soil[5]), (8, 12, soil[5]), (9, 13, earth[4]), (6, 13, soil[4]),
        (6, 11, moss[3]), (7, 11, moss[4]),
        (20, 12, soil[1]), (21, 12, soil[1]), (22, 12, soil[2]),
        (20, 13, soil[0]), (21, 13, soil[0]), (22, 13, soil[1]), (23, 13, soil[1]),
        (20, 14, soil[0]), (21, 14, soil[1]), (22, 14, soil[1]),
    ]:
        put(img, px_x, px_y, col)

    # 2. Pointed bamboo leaves fanning from the joint node (clear lance silhouettes)
    # Left upper pointed leaf: tip at (2, 2) -> base at (10, 6)
    left_upper = [
        (2, 2, fol[1]), (3, 2, fol[0]), (4, 2, fol[0]),
        (3, 3, fol[5]), (4, 3, fol[6]), (5, 3, fol[5]), (6, 3, fol[0]), (7, 3, fol[0]),
        (4, 4, fol[0]), (5, 4, fol[3]), (6, 4, fol[6]), (7, 4, fol[5]), (8, 4, fol[4]), (9, 4, fol[0]),
        (6, 5, fol[0]), (7, 5, fol[2]), (8, 5, fol[4]), (9, 5, fol[5]), (10, 5, fol[0]),
        (8, 6, fol[0]), (9, 6, fol[2]), (10, 6, fol[4]),
    ]
    # Left middle arching pointed leaf: tip at (1, 8) -> base at (10, 8)
    left_mid = [
        (4, 6, fol[0]), (5, 6, fol[0]), (6, 6, fol[0]),
        (2, 7, fol[0]), (3, 7, fol[5]), (4, 7, fol[6]), (5, 7, fol[6]), (6, 7, fol[5]),
        (7, 7, fol[4]), (8, 7, fol[0]), (9, 7, fol[0]),
        (1, 8, fol[1]), (2, 8, fol[4]), (3, 8, fol[3]), (4, 8, fol[3]), (5, 8, fol[4]),
        (6, 8, fol[3]), (7, 8, fol[3]), (8, 8, fol[4]), (9, 8, fol[3]), (10, 8, fol[4]),
        (2, 9, fol[0]), (3, 9, fol[0]), (4, 9, fol[0]), (5, 9, fol[0]), (6, 9, fol[0]),
    ]
    # Left lower small blade: tip at (4, 11)
    left_low = [
        (7, 9, grn[3]), (8, 9, grn[4]), (9, 9, grn[2]),
        (5, 10, grn[0]), (6, 10, grn[4]), (7, 10, grn[3]), (8, 10, grn[2]), (9, 10, grn[0]),
        (4, 11, grn[1]), (5, 11, grn[2]), (6, 11, grn[0]), (7, 11, grn[0]),
    ]
    # Right upper pointed leaf (asymmetrical slightly lower tilt): tip at (29, 3)
    right_upper = [
        (27, 3, fol[0]), (28, 3, fol[0]), (29, 3, fol[1]),
        (24, 4, fol[0]), (25, 4, fol[0]), (26, 4, fol[4]), (27, 4, fol[5]), (28, 4, fol[4]),
        (22, 5, fol[0]), (23, 5, fol[3]), (24, 5, fol[4]), (25, 5, fol[5]), (26, 5, fol[3]), (27, 5, fol[0]),
        (21, 6, fol[0]), (22, 6, fol[3]), (23, 6, fol[4]), (24, 6, fol[2]), (25, 6, fol[0]),
        (21, 7, fol[3]), (22, 7, fol[2]), (23, 7, fol[0]),
    ]
    # Right middle arching pointed leaf: tip at (30, 8)
    right_mid = [
        (25, 6, fol[0]), (26, 6, fol[0]), (27, 6, fol[0]),
        (23, 7, fol[0]), (24, 7, fol[3]), (25, 7, fol[4]), (26, 7, fol[5]), (27, 7, fol[5]),
        (28, 7, fol[4]), (29, 7, fol[0]),
        (21, 8, fol[2]), (22, 8, fol[3]), (23, 8, fol[2]), (24, 8, fol[3]), (25, 8, fol[2]),
        (26, 8, fol[2]), (27, 8, fol[3]), (28, 8, fol[2]), (29, 8, fol[3]), (30, 8, fol[1]),
        (25, 9, fol[0]), (26, 9, fol[0]), (27, 9, fol[0]), (28, 9, fol[0]), (29, 9, fol[0]),
    ]
    # Right lower small blade: tip at (27, 11)
    right_low = [
        (22, 9, grn[1]), (23, 9, grn[3]), (24, 9, grn[2]),
        (22, 10, grn[0]), (23, 10, grn[1]), (24, 10, grn[2]), (25, 10, grn[3]), (26, 10, grn[0]),
        (24, 11, grn[0]), (25, 11, grn[0]), (26, 11, grn[1]), (27, 11, grn[0]),
    ]

    for blade in (left_low, right_low, left_mid, right_mid, left_upper, right_upper):
        for bx, by, bc in blade:
            put(img, bx, by, bc)

    # 3. Single thick upright green bamboo stalk (x=11..20, width 10px, flaring to 10..21 at joint rings)
    # First fill main upright cylinder body from y=5..13
    cyl_cols = {
        11: fol[0],
        12: fol[4],
        13: fol[6],  # vertical glossy highlight on top-left lit side
        14: fol[5],
        15: fol[4],
        16: fol[3],
        17: fol[2],
        18: fol[2],
        19: fol[1],
        20: fol[0],
    }
    for y in range(5, 14):
        for x, col in cyl_cols.items():
            put(img, x, y, col)

    # Diagonally snapped top (y=0..6) showing 3/4 oval cut woody wall & dark hollow bore inside
    snap_rows = {
        0: [
            (12, fol[0]), (13, fol[0]), (14, fol[0]),
        ],
        1: [
            (11, fol[0]), (12, straw[5]), (13, straw[5]), (14, straw[4]), (15, fol[0]), (16, fol[0]),
        ],
        2: [
            (11, fol[0]), (12, straw[5]), (13, dwood[0]), (14, dwood[0]), (15, dwood[0]),
            (16, straw[3]), (17, fol[0]), (18, fol[0]),
        ],
        3: [
            (11, fol[0]), (12, fol[5]), (13, straw[5]), (14, dwood[0]), (15, dwood[0]),
            (16, straw[0]), (17, straw[1]), (18, straw[4]), (19, fol[0]),
        ],
        4: [
            (11, fol[0]), (12, fol[5]), (13, fol[6]), (14, straw[5]), (15, dwood[1]),
            (16, straw[0]), (17, straw[1]), (18, straw[3]), (19, straw[3]), (20, fol[0]),
        ],
        5: [
            (11, fol[0]), (12, fol[4]), (13, fol[6]), (14, fol[5]), (15, straw[5]),
            (16, straw[4]), (17, straw[4]), (18, straw[3]), (19, straw[2]), (20, fol[0]),
        ],
        6: [
            (11, fol[0]), (12, fol[4]), (13, fol[6]), (14, fol[5]), (15, fol[4]),
            (16, fol[3]), (17, straw[3]), (18, straw[2]), (19, fol[1]), (20, fol[0]),
        ],
    }
    for y, row_pixels in snap_rows.items():
        for x, col in row_pixels:
            put(img, x, y, col)

    # Clear Joint Ring 1 (y=8..10, flaring 1px wider to x=10 and x=21, curving downward in 3/4 view)
    joint1 = [
        # Sides of ring at y=8
        (10, 8, fol[0]), (11, 8, moss[4]), (12, 8, moss[5]),
        (19, 8, moss[3]), (20, 8, moss[2]), (21, 8, fol[0]),
        # Front curved ridge of ring at y=9 + side dark creases
        (10, 9, fol[0]), (11, 9, fol[1]), (12, 9, fol[2]),
        (13, 9, moss[5]), (14, 9, fol[6]), (15, 9, moss[5]), (16, 9, moss[4]), (17, 9, moss[3]), (18, 9, moss[2]),
        (19, 9, fol[0]), (20, 9, fol[0]),
        # Dark nodal crease right beneath front arc at y=10
        (12, 10, fol[3]), (13, 10, fol[3]), (14, 10, fol[3]), (15, 10, fol[2]),
        (16, 10, fol[1]), (17, 10, fol[1]), (18, 10, fol[0]),
    ]
    for x, y, col in joint1:
        put(img, x, y, col)

    # Clear Joint Ring 2 near base (y=11..13, flaring to x=10..21) + base seated in soil (y=14)
    joint2 = [
        (10, 11, fol[0]), (11, 11, moss[4]), (12, 11, moss[5]),
        (19, 11, moss[3]), (20, 11, moss[2]), (21, 11, fol[0]),
        (10, 12, fol[0]), (11, 12, fol[1]), (12, 12, fol[2]),
        (13, 12, moss[5]), (14, 12, moss[5]), (15, 12, moss[4]), (16, 12, straw[3]), (17, 12, moss[3]), (18, 12, moss[2]),
        (19, 12, fol[0]), (20, 12, fol[0]),
        # Lower base entering soil at y=13..14 with curved contact shadow
        (11, 13, fol[0]), (12, 13, fol[3]), (13, 13, fol[4]), (14, 13, fol[3]), (15, 13, fol[2]),
        (16, 13, fol[1]), (17, 13, fol[1]), (18, 13, fol[0]), (19, 13, fol[1]), (20, 13, fol[0]),
        (11, 14, soil[0]), (12, 14, fol[0]), (13, 14, fol[2]), (14, 14, fol[3]), (15, 14, fol[2]),
        (16, 14, fol[1]), (17, 14, fol[1]), (18, 14, fol[0]), (19, 14, soil[0]), (20, 14, soil[0]),
        (12, 15, soil[0]), (13, 15, soil[0]), (14, 15, soil[0]), (15, 15, soil[0]),
        (16, 15, soil[0]), (17, 15, soil[0]), (18, 15, soil[0]),
    ]
    for x, y, col in joint2:
        put(img, x, y, col)

    # Ensure draw reference used cleanly (explicit 1px highlight touch via ImageDraw.point)
    draw.point([(13, 7), (13, 11)], fill=fol[6])
    return img


def draw_giant_acorn_root():
    """32x32 strict 3/4 top-down big acorn on its side with scaly cap, small crack, and thin curling root."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    earth = PAL["earth"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    moss = PAL["moss"]

    # 1. Organic 3/4 earth / soil bed beneath the acorn and root (y=17..29, x=2..29)
    soil_mask = set()
    for y in range(16, 30):
        for x in range(2, 30):
            d1 = ((x - 15.5) / 13.6) ** 2 + ((y - 23.2) / 6.1) ** 2
            d2 = ((x - 9.0) / 7.5) ** 2 + ((y - 22.0) / 5.0) ** 2
            d3 = ((x - 22.0) / 8.0) ** 2 + ((y - 24.0) / 5.2) ** 2
            if min(d1, d2, d3) <= 1.0:
                soil_mask.add((x, y))

    for (x, y) in soil_mask:
        n_up = (x, y - 1) in soil_mask
        n_dn = (x, y + 1) in soil_mask
        n_lt = (x - 1, y) in soil_mask
        n_rt = (x + 1, y) in soil_mask

        if not n_dn or not n_lt or not n_rt:
            col = soil[0]
        elif not n_up:
            col = soil[1] if x < 16 else soil[0]
        elif (x, y + 2) not in soil_mask:
            # 3/4 front lip depth of the soil patch
            col = soil[1] if x > 14 else soil[2]
        else:
            # Top plane of soil lit from top-left
            shade_val = (x - 4) * 0.45 + (y - 17) * 1.1
            if shade_val < 6.5:
                col = earth[4]
            elif shade_val < 11.5:
                col = soil[4]
            elif shade_val < 16.5:
                col = soil[3]
            else:
                col = soil[2]
        put(img, x, y, col)

    # Soil clods, pebbles, and small moss accents at rim
    soil_details = [
        (5, 21, soil[5]), (6, 21, soil[5]), (7, 22, earth[4]),
        (9, 25, soil[4]), (10, 25, earth[4]), (13, 26, soil[4]),
        (24, 26, soil[1]), (25, 26, soil[1]), (15, 27, soil[2]),
        (4, 19, moss[2]), (5, 19, moss[4]), (5, 20, moss[3]),
        (26, 19, moss[2]), (27, 20, moss[3]),
    ]
    for dx, dy, dc in soil_details:
        if (dx, dy) in soil_mask:
            put(img, dx, dy, dc)

    # Soft opaque contact shadow directly under the acorn body & cap
    for y in range(18, 24):
        for x in range(5, 27):
            if (x, y) in soil_mask:
                dist = ((x - 15.8) / 10.6) ** 2 + ((y - 20.6) / 2.5) ** 2
                if dist <= 0.62:
                    put(img, x, y, soil[0])
                elif dist <= 1.0:
                    put(img, x, y, soil[1])

    # 2. Glossy Acorn Nut Shell lying on its side (x=10..28, y=5..20), tapering to single tip at (28, 14)
    nut_mask = set()
    nut_profile = {}
    for x in range(10, 28):
        cy = 12.2 + 0.11 * (x - 12.0)
        if x <= 17:
            r = 7.35 - 0.04 * ((17 - x) ** 1.3)
        else:
            t = (x - 17.0) / 10.6
            r = 7.35 * ((1.0 - (t ** 1.65)) ** 0.62)
        nut_profile[x] = (cy, r)
        y_min = int(math.ceil(cy - r))
        y_max = int(math.floor(cy + r))
        for y in range(y_min, y_max + 1):
            nut_mask.add((x, y))
    # Distinct pointed acorn tip (mucro)
    nut_mask.add((28, 14))
    nut_profile[28] = (14.0, 0.8)

    for (x, y) in nut_mask:
        is_border = any(
            (x + dx, y + dy) not in nut_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, dwood[0] if x == 28 else wood[0])
            continue

        cy, r = nut_profile[x]
        ny = (y - cy) / max(r, 1.0)
        nx = (x - 17.5) / 10.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.45 + ny * ny * 0.88)))

        # Light vector from top-left-above in 3/4 view
        dot = (-0.38 * nx) + (-0.68 * ny) + (0.62 * nz)

        # Subtle longitudinal acorn shell grain stripes
        stripe = 0.0
        if 14 <= x <= 25:
            if -0.22 <= ny <= -0.10:
                stripe = 0.06
            elif 0.18 <= ny <= 0.30:
                stripe = -0.06
        val = dot + stripe

        # Broad glossy top-plane highlight & rich chestnut front/bottom shading
        if 15 <= x <= 21 and -0.66 <= ny <= -0.34 and val > 0.72:
            col = cedar[6]
        elif val > 0.68:
            col = fwood[5]
        elif val > 0.48:
            col = fwood[4]
        elif val > 0.24:
            col = fwood[3]
        elif val > 0.02:
            col = wood[4]
        elif val > -0.18:
            col = wood[3]
        else:
            # Slight reflected ground light right above bottom outline
            if (x, y + 2) not in nut_mask and 15 <= x <= 22:
                col = wood[3]
            else:
                col = wood[2]
        put(img, x, y, col)

    # Crisp specular highlight core on upper-left top plane of the glossy shell
    for hx, hy, hc in [
        (16, 7, cedar[6]), (17, 7, cream[5]), (18, 7, cream[5]), (19, 7, cedar[6]),
        (15, 8, cedar[6]), (16, 8, cedar[6]), (17, 8, cedar[6]), (18, 8, fwood[5]), (20, 8, cedar[6]),
    ]:
        if (hx, hy) in nut_mask:
            put(img, hx, hy, hc)

    # 3. Scaly Cap (cupule) overlapping the left end of the acorn in 3/4 view (x=5..14, y=3..20)
    cap_mask = set()
    for y in range(3, 21):
        dy = (y - 11.7) / 8.6
        if abs(dy) > 1.0:
            continue
        # Left dome curve
        left_x = int(math.ceil(9.6 - 4.7 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        # Right 3/4 overlapping rim curving forward across the nut with subtle scale scallop
        scallop = 1 if (y % 3 == 1 and 6 <= y <= 17) else 0
        right_x = int(round(13.6 - 2.1 * (dy * dy))) + scallop
        for x in range(left_x, right_x + 1):
            cap_mask.add((x, y))

    # Cast shadow from overhanging cap rim onto the nut shell (1px right of cap)
    for (x, y) in list(nut_mask):
        if (x, y) not in cap_mask and ((x - 1, y) in cap_mask or (x - 2, y) in cap_mask):
            is_nut_border = any(
                (x + dx, y + dy) not in nut_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if not is_nut_border:
                if (x - 1, y) in cap_mask:
                    put(img, x, y, wood[1] if y > 12 else wood[2])
                elif y > 13:
                    put(img, x, y, wood[2])

    # Render scaly cap with staggered diamond scales shaded by 3/4 top-left dome normal
    for (x, y) in cap_mask:
        is_border = any(
            (x + dx, y + dy) not in cap_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            # Darkest shade of cap ramp; upper-left uses cha[0], lower/right rim uses darkwood[0]
            put(img, x, y, cha[0] if (x < 11 and y < 12) else dwood[0])
            continue

        ny = (y - 11.7) / 8.5
        nx = (x - 9.5) / 5.0
        if ny < -0.35:
            base = 5 if nx < 0.2 else 4
        elif ny < 0.15:
            base = 4 if nx < 0.1 else 3
        elif ny < 0.55:
            base = 3 if nx < -0.1 else 2
        else:
            base = 2

        # Staggered overlapping diamond scale pattern
        sx = (x + (y // 2) * 2) % 3
        sy = y % 2
        if sx == 2 or (sy == 1 and sx == 1):
            idx = max(1, base - 1)  # dark crevice between scales
            col = dwood[1] if idx == 1 and ny > 0.35 else cha[idx]
        elif sy == 0 and sx == 0:
            idx = min(6, base + 1)  # top-left lit tip of individual scale
            col = cha[idx]
        else:
            col = cha[base]
        put(img, x, y, col)

    # Woody stem stub on left of cap with 3/4 cut end face (x=1..5, y=9..13)
    stem_pixels = [
        (2, 9, dwood[0]), (3, 9, dwood[0]), (4, 9, dwood[0]),
        (1, 10, dwood[0]), (2, 10, cedar[5]), (3, 10, cha[5]), (4, 10, cha[4]), (5, 10, cha[4]),
        (1, 11, dwood[0]), (2, 11, cedar[4]), (3, 11, cha[3]), (4, 11, cha[3]), (5, 11, cha[2]),
        (2, 12, dwood[0]), (3, 12, dwood[1]), (4, 12, dwood[1]), (5, 12, dwood[1]),
        (3, 13, dwood[0]), (4, 13, dwood[0]), (5, 13, dwood[0]),
    ]
    for sx, sy, sc in stem_pixels:
        put(img, sx, sy, sc)

    # 4. Small crack along the right-front shell leading to the germinating tip
    crack_fissure = [
        (19, 14, wood[0]), (20, 15, dwood[0]), (21, 15, dwood[0]),
        (22, 14, dwood[0]), (23, 14, dwood[0]), (24, 15, dwood[0]),
        (25, 15, dwood[0]), (26, 15, dwood[0]),
    ]
    crack_lips = [
        (20, 14, wood[2]), (22, 13, wood[2]), (24, 14, wood[1]),
        (20, 16, cedar[4]), (21, 16, cedar[5]), (22, 15, cream[3]),
        (23, 15, cedar[5]), (24, 16, cream[3]), (25, 16, cream[4]),
    ]
    for cx, cy, cc in crack_lips + crack_fissure:
        put(img, cx, cy, cc)

    # 5. Small dark burrow hole in soil + displaced crumbs where thin root dives into earth
    burrow_pit = {(18, 25), (18, 26), (19, 26)}
    for bx, by, bc in [
        (18, 25, soil[0]), (19, 25, soil[0]), (18, 26, soil[0]), (19, 26, soil[1]),
        (17, 24, soil[5]), (17, 25, earth[4]), (18, 24, soil[4]),
        (17, 26, soil[3]), (20, 26, earth[4]), (21, 26, soil[4]),
    ]:
        put(img, bx, by, bc)

    # Contact shadow on soil directly under the curling root arc
    for sx, sy in [
        (27, 22), (26, 23), (25, 24), (24, 25), (23, 26), (22, 26), (21, 26),
    ]:
        if (sx, sy) in soil_mask:
            put(img, sx, sy, soil[0])

    # One thin cream root curling out from the cracked tip into the soil burrow
    root_core = {
        # Lit upper/inner edge
        (26, 15): cream[5],
        (27, 16): cream[6],
        (27, 17): cream[6],
        (27, 18): cream[5],
        (27, 19): cream[5],
        (26, 20): cream[5],
        (25, 21): cream[6],
        (24, 22): cream[6],
        (23, 23): cream[6],
        (22, 23): cream[5],
        (21, 23): cream[5],
        (20, 24): cream[4],
        (19, 24): cream[3],
        # Shaded lower/outer edge (2px thin radicle tapering to 1px entering soil)
        (26, 16): cream[3],
        (28, 17): cream[3],
        (28, 18): cream[3],
        (28, 19): cream[2],
        (27, 20): cream[2],
        (26, 21): cream[3],
        (25, 22): cream[3],
        (24, 23): cream[2],
        (23, 24): cream[3],
        (22, 24): cream[2],
        (21, 24): cream[2],
        (20, 25): cream[2],
        (19, 25): cream[2],
    }

    # Outline root with darkest shade of cream ramp (cream[0]), leaving emergence & burrow pit clean
    for (rx, ry) in root_core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = rx + dx, ry + dy
            if (nx_p, ny_p) in root_core:
                continue
            if nx_p <= 26 and ny_p <= 15:
                continue
            if (nx_p, ny_p) in burrow_pit:
                continue
            put(img, nx_p, ny_p, cream[0])

    for (rx, ry), rcol in root_core.items():
        put(img, rx, ry, rcol)

    draw.point([(27, 16), (24, 22)], fill=cream[6])
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-hollow-reed-fan", (32, 16), draw_hollow_reed_fan()),
        ("fa-giant-acorn-root", (32, 32), draw_giant_acorn_root()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()