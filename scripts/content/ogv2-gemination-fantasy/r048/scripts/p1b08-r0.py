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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}
TRANSPARENT = (0, 0, 0, 0)


def C(ramp, idx):
    return PAL[ramp][idx]


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(draw, x0, x1, y, color):
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    if x0 <= x1 and y0 <= y1:
        draw.rectangle([x0, y0, x1, y1], fill=color)


def put_points(img, coords, color):
    for x, y in coords:
        set_px(img, x, y, color)


def outline_region(img, coords_set, outline_color):
    for (x, y) in coords_set:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in coords_set:
                is_edge = True
                break
        if is_edge:
            set_px(img, x, y, outline_color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def build_ribbon_topiary():
    """
    fa-garden-ribbon-topiary (32x32):
    A short bare trunk supports two broad boxwood loops with clear openings
    and two clipped green tails pointing down on either side.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow & small mulched soil ring under trunk
    hspan(draw, 5, 10, 28, C("ink", 0))
    hspan(draw, 6, 9, 29, C("ink", 0))
    hspan(draw, 21, 26, 28, C("ink", 0))
    hspan(draw, 22, 25, 29, C("ink", 0))

    soil_spans = {
        26: (12, 19),
        27: (10, 21),
        28: (10, 21),
        29: (11, 20),
        30: (13, 18),
    }
    for y, (x0, x1) in soil_spans.items():
        hspan(draw, x0, x1, y, C("soil", 0))
    hspan(draw, 13, 16, 26, C("soil", 2))
    hspan(draw, 17, 18, 26, C("soil", 1))
    hspan(draw, 11, 13, 27, C("soil", 3))
    hspan(draw, 14, 17, 27, C("soil", 2))
    hspan(draw, 18, 20, 27, C("soil", 1))
    hspan(draw, 11, 13, 28, C("soil", 2))
    hspan(draw, 14, 18, 28, C("soil", 1))
    hspan(draw, 12, 18, 29, C("soil", 0))
    hspan(draw, 13, 18, 30, C("ink", 0))
    put_points(img, [(12, 27), (15, 28)], C("soil", 3))

    # 2. Short bare wooden trunk (x=13..18, y=18..28) clearly visible between tails
    rect(draw, 13, 18, 18, 27, C("wood", 0))
    for y in range(18, 27):
        if y <= 19:
            # Cast shadow directly under boxwood knot
            set_px(img, 14, y, C("wood", 1))
            set_px(img, 15, y, C("wood", 1))
            set_px(img, 16, y, C("wood", 0))
            set_px(img, 17, y, C("wood", 0))
        elif y == 20:
            set_px(img, 14, y, C("wood", 3))
            set_px(img, 15, y, C("wood", 2))
            set_px(img, 16, y, C("wood", 1))
            set_px(img, 17, y, C("wood", 1))
        else:
            set_px(img, 14, y, C("wood", 5))
            set_px(img, 15, y, C("wood", 4))
            set_px(img, 16, y, C("wood", 3))
            set_px(img, 17, y, C("wood", 1))
    # Bark texture & root flare
    put_points(img, [(15, 23), (16, 25)], C("wood", 2))
    put_points(img, [(14, 25)], C("wood", 4))
    set_px(img, 12, 27, C("wood", 0))
    set_px(img, 13, 27, C("wood", 4))
    set_px(img, 14, 27, C("wood", 5))
    set_px(img, 15, 27, C("wood", 3))
    set_px(img, 16, 27, C("wood", 2))
    set_px(img, 17, 27, C("wood", 1))
    set_px(img, 18, 27, C("wood", 1))
    set_px(img, 19, 27, C("wood", 0))
    put_points(img, [(13, 28), (15, 28), (18, 28)], C("wood", 0))
    set_px(img, 14, 28, C("wood", 3))
    set_px(img, 16, 28, C("wood", 2))
    set_px(img, 17, 28, C("wood", 1))

    # 3. Two clipped green tails pointing down on either side (gap at x=12 and x=19)
    left_tail_spans = {
        17: (7, 11),
        18: (6, 11),
        19: (5, 11),
        20: (4, 11),
        21: (4, 11),
        22: (4, 11),
        23: (4, 10),
        24: (4, 10),
        25: (5, 9),
        26: (5, 8),
        27: (6, 7),
    }
    left_tail_pts = set()
    for y, (x0, x1) in left_tail_spans.items():
        for x in range(x0, x1 + 1):
            left_tail_pts.add((x, y))
            # 3/4 top-left lit plane vs right/lower thickness
            if y <= 19 and x >= 8:
                col = C("foliage", 1)
            elif x <= 6 and 19 <= y <= 23:
                col = C("foliage", 5)
            elif x <= 8 and 19 <= y <= 23:
                col = C("foliage", 4)
            elif x <= 7 and y == 24:
                col = C("foliage", 3)
            elif x >= 9 or y >= 25:
                col = C("foliage", 1) if (x >= 10 or y >= 26) else C("foliage", 2)
            else:
                col = C("foliage", 3)
            set_px(img, x, y, col)
    outline_region(img, left_tail_pts, C("foliage", 0))
    put_points(img, [(5, 20), (5, 21), (6, 20)], C("foliage", 5))
    set_px(img, 5, 21, C("foliage", 6))
    put_points(img, [(7, 22), (6, 23)], C("lawn", 4))

    right_tail_pts = set()
    for y, (lx0, lx1) in left_tail_spans.items():
        x0, x1 = 31 - lx1, 31 - lx0
        for x in range(x0, x1 + 1):
            right_tail_pts.add((x, y))
            if y <= 19 and x <= 23:
                col = C("foliage", 1)
            elif 21 <= x <= 23 and 20 <= y <= 22:
                col = C("foliage", 4)
            elif 21 <= x <= 24 and 20 <= y <= 23:
                col = C("foliage", 3)
            elif x >= 25 or y >= 25:
                col = C("foliage", 1)
            else:
                col = C("foliage", 2)
            set_px(img, x, y, col)
    outline_region(img, right_tail_pts, C("foliage", 0))
    put_points(img, [(21, 20), (22, 21)], C("foliage", 5))
    put_points(img, [(23, 22), (24, 21)], C("foliage", 4))

    # 4. Two broad boxwood loops with clear transparent openings
    left_loop_spans = {
        2: (5, 9),
        3: (3, 11),
        4: (2, 12),
        5: (2, 13),
        6: (1, 13),
        7: (1, 13),
        8: (1, 13),
        9: (1, 13),
        10: (1, 13),
        11: (1, 13),
        12: (1, 13),
        13: (1, 13),
        14: (1, 13),
        15: (2, 13),
        16: (2, 12),
        17: (3, 11),
        18: (5, 9),
    }
    left_hole_spans = {
        9: (6, 9),
        10: (5, 9),
        11: (5, 9),
        12: (6, 9),
    }
    left_hole_pts = {
        (x, y)
        for y, (x0, x1) in left_hole_spans.items()
        for x in range(x0, x1 + 1)
    }
    left_loop_pts = {
        (x, y)
        for y, (x0, x1) in left_loop_spans.items()
        for x in range(x0, x1 + 1)
        if (x, y) not in left_hole_pts
    }

    for (x, y) in left_loop_pts:
        # 3/4 perspective: top plane on upper arch (y=3..5) and inner lower arch (y=13..14)
        if y <= 5:
            col = C("foliage", 5) if x <= 9 else C("foliage", 4)
        elif y == 6:
            col = C("foliage", 4) if x <= 7 else C("foliage", 3)
        elif y in (7, 8):
            if x <= 3:
                col = C("foliage", 5) if x == 2 else C("foliage", 4)
            else:
                col = C("foliage", 2) if y == 8 else C("foliage", 3)
        elif 9 <= y <= 12:
            if x <= 3:
                col = C("foliage", 4) if x == 2 else C("foliage", 3)
            else:
                col = C("foliage", 2)
        elif y == 14:
            # Inner top plane of lower ribbon arch catching light through opening
            col = C("foliage", 4) if 4 <= x <= 9 else C("foliage", 3)
        elif y == 15:
            col = C("foliage", 3) if x <= 6 else C("foliage", 2)
        else:
            col = C("foliage", 2) if (y == 16 and x <= 5) else C("foliage", 1)
        set_px(img, x, y, col)

    outline_region(img, left_loop_pts, C("foliage", 0))
    # Bright top-left foliage cluster highlights & clipped leaf texture on left loop
    put_points(
        img,
        [(5, 3), (6, 3), (7, 3), (4, 4), (5, 4), (6, 4), (3, 5), (2, 7), (2, 8)],
        C("foliage", 6),
    )
    put_points(img, [(8, 4), (9, 4), (3, 6), (6, 14), (7, 14)], C("foliage", 5))
    put_points(img, [(4, 6), (7, 6), (10, 5), (3, 13), (5, 15), (8, 15)], C("lawn", 3))

    # Right loop (mirrored silhouette with clear hole, shaded for top-left light)
    right_hole_pts = {(31 - x, y) for (x, y) in left_hole_pts}
    right_loop_pts = {
        (31 - x, y)
        for (x, y) in left_loop_pts
    }

    for (x, y) in right_loop_pts:
        if y <= 5:
            col = C("foliage", 5) if x <= 25 else C("foliage", 4)
        elif y == 6:
            col = C("foliage", 4) if x <= 24 else C("foliage", 3)
        elif y in (7, 8):
            if x >= 28:
                col = C("foliage", 2) if x == 28 else C("foliage", 1)
            else:
                col = C("foliage", 2) if y == 8 else C("foliage", 3)
        elif 9 <= y <= 12:
            if x >= 27:
                # Inner right wall faces top-left slightly at x=27, outer x=29 is dark
                col = C("foliage", 3) if x == 27 else (C("foliage", 2) if x == 28 else C("foliage", 1))
            else:
                col = C("foliage", 2)
        elif y == 14:
            col = C("foliage", 4) if 22 <= x <= 26 else C("foliage", 2)
        elif y == 15:
            col = C("foliage", 2)
        else:
            col = C("foliage", 1)
        set_px(img, x, y, col)

    outline_region(img, right_loop_pts, C("foliage", 0))
    put_points(img, [(22, 3), (23, 3), (21, 4), (22, 4)], C("foliage", 6))
    put_points(img, [(24, 3), (25, 4), (20, 5), (27, 9), (23, 14), (24, 14)], C("foliage", 5))
    put_points(img, [(26, 6), (28, 7), (28, 11), (25, 15)], C("foliage", 2))

    # Ensure clear openings remain strictly transparent
    for x, y in left_hole_pts | right_hole_pts:
        set_px(img, x, y, TRANSPARENT)

    # 5. Central 3D boxwood knot bulging forward between the two loops (x=12..19, y=5..18)
    knot_spans = {
        5: (14, 17),
        6: (13, 18),
        7: (12, 19),
        8: (12, 19),
        9: (12, 19),
        10: (12, 19),
        11: (12, 19),
        12: (12, 19),
        13: (12, 19),
        14: (12, 19),
        15: (12, 19),
        16: (12, 19),
        17: (13, 18),
        18: (14, 17),
    }
    knot_pts = {
        (x, y)
        for y, (x0, x1) in knot_spans.items()
        for x in range(x0, x1 + 1)
    }
    for (x, y) in knot_pts:
        if y <= 8:
            col = C("foliage", 6) if x <= 15 else C("foliage", 5)
        elif y <= 10:
            col = C("foliage", 5) if x <= 16 else C("foliage", 4)
        elif y <= 13:
            col = C("foliage", 4) if x <= 15 else C("foliage", 3)
        elif y <= 15:
            col = C("foliage", 3) if x <= 15 else C("foliage", 2)
        else:
            col = C("foliage", 1)
        set_px(img, x, y, col)

    outline_region(img, knot_pts, C("foliage", 0))
    put_points(img, [(14, 6), (15, 6), (13, 7), (14, 7)], C("foliage", 6))
    put_points(img, [(15, 11), (14, 13), (17, 10)], C("lawn", 3))
    put_points(img, [(16, 14), (17, 15)], C("foliage", 1))

    return img


def build_forked_carrot():
    """
    fa-garden-forked-carrot (32x16):
    A freshly lifted orange carrot lies diagonally on the soil, its thick root
    splitting into two blunt points below a short fan of green tops.
    """
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Diagonal freshly disturbed garden soil patch & contact shadow (x=1..29, y=3..14)
    soil_spans = {
        3: (16, 23),
        4: (11, 26),
        5: (7, 28),
        6: (4, 29),
        7: (2, 29),
        8: (1, 29),
        9: (1, 28),
        10: (2, 27),
        11: (2, 25),
        12: (3, 22),
        13: (4, 19),
        14: (5, 15),
    }
    soil_pts = {
        (x, y)
        for y, (x0, x1) in soil_spans.items()
        for x in range(x0, x1 + 1)
    }
    for (x, y) in soil_pts:
        # Upper-left soil clods lit, lower-right & under-carrot shaded
        if y <= 6 and x <= 15:
            col = C("soil", 3)
        elif y >= 11 or x >= 24:
            col = C("soil", 1)
        else:
            col = C("soil", 2)
        set_px(img, x, y, col)
    outline_region(img, soil_pts, C("soil", 0))

    # Crumbly top-left clod highlights & deep contact shadow directly beneath carrot/tops
    put_points(
        img,
        [(13, 5), (14, 5), (8, 6), (9, 6), (5, 7), (3, 8), (17, 4), (18, 4)],
        C("soil", 4),
    )
    put_points(img, [(6, 7), (10, 5), (15, 4), (17, 12), (18, 12)], C("soil", 3))

    # Opaque dark contact shadow under carrot root, fork crotch, and green fan
    for y, (x0, x1) in {
        8: (6, 12),
        9: (5, 11),
        10: (14, 25),
        11: (13, 23),
        12: (11, 18),
        13: (7, 15),
    }.items():
        for x in range(x0, x1 + 1):
            if (x, y) in soil_pts:
                set_px(img, x, y, C("soil", 0) if y <= 11 else C("soil", 1))

    # 2. Short fan of green tops at upper-right crown (x=20..30, y=1..10)
    leaf_pts = set()
    # Upper short frond
    for y, (x0, x1) in {1: (24, 26), 2: (22, 27), 3: (21, 26), 4: (20, 24)}.items():
        for x in range(x0, x1 + 1):
            leaf_pts.add((x, y))
    # Middle short frond
    for y, (x0, x1) in {4: (23, 29), 5: (21, 30), 6: (21, 29), 7: (23, 27)}.items():
        for x in range(x0, x1 + 1):
            leaf_pts.add((x, y))
    # Lower short frond
    for y, (x0, x1) in {7: (20, 26), 8: (21, 27), 9: (22, 26), 10: (23, 25)}.items():
        for x in range(x0, x1 + 1):
            leaf_pts.add((x, y))

    for (x, y) in leaf_pts:
        if y <= 3:
            col = C("foliage", 5)
        elif y <= 5:
            col = C("foliage", 5) if x <= 26 else C("foliage", 4)
        elif y <= 7:
            col = C("foliage", 3) if x <= 25 else C("foliage", 2)
        else:
            col = C("foliage", 2) if x <= 24 else C("foliage", 1)
        set_px(img, x, y, col)

    outline_region(img, leaf_pts, C("foliage", 0))
    # Feathery notches & bright top-left leaflet highlights
    set_px(img, 28, 3, TRANSPARENT)
    put_points(img, [(23, 2), (24, 2), (25, 2), (24, 5), (25, 5)], C("foliage", 6))
    put_points(img, [(22, 3), (26, 4), (27, 5), (22, 7)], C("foliage", 5))
    put_points(img, [(21, 5), (22, 6), (23, 8)], C("foliage", 4))
    put_points(img, [(25, 6), (26, 6), (24, 9)], C("foliage", 1))

    # 3. Freshly lifted diagonal orange carrot splitting into two blunt points
    # Column-wise intervals: list of (y_top, y_bot) per x
    carrot_cols = {
        22: [(4, 7)],
        21: [(3, 8)],
        20: [(2, 9)],
        19: [(2, 9)],
        18: [(2, 9)],
        17: [(3, 10)],
        16: [(3, 10)],
        15: [(3, 11)],
        14: [(3, 11)],
        13: [(3, 12)],
        # Split into upper blunt leg & lower blunt leg with visible soil gap between them
        12: [(3, 7), (8, 12)],
        11: [(3, 7), (9, 13)],
        10: [(3, 7), (9, 13)],
        9: [(3, 7), (10, 14)],
        8: [(3, 7), (10, 14)],
        7: [(4, 8), (10, 14)],
        6: [(4, 8), (10, 13)],
        5: [(4, 8), (11, 12)],
        4: [(4, 7)],
        3: [(5, 6)],
    }

    upper_leg_pts = set()
    lower_leg_pts = set()
    body_pts = set()

    for x, segs in carrot_cols.items():
        if len(segs) == 1 and x >= 13:
            y0, y1 = segs[0]
            for y in range(y0, y1 + 1):
                body_pts.add((x, y))
        elif len(segs) == 1 and x < 13:
            y0, y1 = segs[0]
            for y in range(y0, y1 + 1):
                upper_leg_pts.add((x, y))
        else:
            (uy0, uy1), (ly0, ly1) = segs
            for y in range(uy0, uy1 + 1):
                upper_leg_pts.add((x, y))
            for y in range(ly0, ly1 + 1):
                lower_leg_pts.add((x, y))

    all_carrot_pts = body_pts | upper_leg_pts | lower_leg_pts

    # Shade each vertical slice of the thick body and both blunt forked legs in 3/4 view
    for x, segs in carrot_cols.items():
        for (y0, y1) in segs:
            span_h = max(1, y1 - y0)
            for y in range(y0, y1 + 1):
                t = (y - y0) / span_h
                if t <= 0.30:
                    col = C("orange", 4)
                elif t <= 0.62:
                    col = C("orange", 3)
                elif t <= 0.82:
                    col = C("orange", 2)
                else:
                    col = C("orange", 1)
                set_px(img, x, y, col)

    outline_region(img, all_carrot_pts, C("orange", 0))
    # Explicit crotch division crease at x=12..13 where the thick root splits
    put_points(img, [(12, 7), (12, 8), (13, 8)], C("orange", 0))
    set_px(img, 14, 8, C("orange", 2))

    # Top-plane specular highlights along main shoulder and both blunt forked legs
    put_points(
        img,
        [(16, 4), (17, 4), (18, 3), (19, 3), (14, 4), (15, 4)],
        C("orange", 5),
    )
    put_points(img, [(8, 4), (9, 4), (10, 4), (6, 5), (7, 5)], C("orange", 5))
    put_points(img, [(8, 11), (9, 11), (10, 10)], C("orange", 4))
    # Blunt tip volume so both rounded root ends read thick and blunt
    put_points(img, [(4, 5), (5, 5)], C("orange", 4))
    put_points(img, [(4, 6), (5, 6)], C("orange", 3))
    put_points(img, [(6, 11), (7, 11)], C("orange", 4))
    put_points(img, [(6, 12), (7, 12)], C("orange", 2))

    # Root lenticel ridges & green crown collar transition + tiny clinging dirt speck
    put_points(img, [(18, 5), (18, 6), (15, 6), (15, 7), (10, 5), (9, 12)], C("orange", 2))
    put_points(img, [(16, 8), (17, 8), (19, 7)], C("orange", 1))
    put_points(img, [(21, 5), (21, 6)], C("moss", 2))
    set_px(img, 20, 5, C("moss", 3))
    set_px(img, 13, 10, C("soil", 1))

    return img


def build_red_cabbage_planter():
    """
    fa-garden-red-cabbage-planter (32x32):
    Curled purple ceramic cabbage leaves form a low open planter, with a single
    upright yellow crocus rising above the notched front rim.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath the ceramic planter base
    for y, (x0, x1) in {
        27: (6, 25),
        28: (5, 26),
        29: (6, 25),
        30: (9, 22),
    }.items():
        hspan(draw, x0, x1, y, C("ink", 0))
    put_points(img, [(5, 28), (26, 28), (9, 30), (22, 30)], C("pavement", 0))

    # 2. Back rim of curled purple ceramic cabbage leaves (y=10..17, x=4..27)
    back_rim_pts = set()
    for y, (x0, x1) in {
        10: (12, 19),
        11: (6, 25),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (5, 26),
        16: (5, 26),
    }.items():
        for x in range(x0, x1 + 1):
            back_rim_pts.add((x, y))
    # Scallop indentations between back-left, back-center, and back-right cabbage leaves
    for pt in [(10, 11), (11, 11), (20, 11), (21, 11)]:
        back_rim_pts.discard(pt)

    for (x, y) in back_rim_pts:
        if y <= 12:
            col = C("pink", 4) if x <= 16 else C("pink", 3)
        elif y == 13:
            col = C("pink", 3) if x <= 14 else C("pink", 2)
        else:
            col = C("pink", 1) if x <= 13 else C("rooftile", 1)
        set_px(img, x, y, col)
    outline_region(img, back_rim_pts, C("ink", 0))
    # Glossy ceramic highlights on back rolled leaf crests
    put_points(img, [(7, 12), (8, 12), (13, 11)], C("pink", 5))
    put_points(img, [(22, 12), (23, 12)], C("pink", 4))

    # 3. Side outward-curled purple ceramic cabbage leaves (x=2..9 and x=22..29, y=13..26)
    left_side_spans = {
        13: (3, 7),
        14: (2, 8),
        15: (2, 9),
        16: (2, 9),
        17: (2, 9),
        18: (3, 9),
        19: (3, 9),
        20: (3, 9),
        21: (3, 9),
        22: (4, 9),
        23: (4, 9),
        24: (5, 9),
        25: (6, 9),
    }
    left_side_pts = {
        (x, y)
        for y, (x0, x1) in left_side_spans.items()
        for x in range(x0, x1 + 1)
    }
    for (x, y) in left_side_pts:
        if y <= 16 and x <= 6:
            col = C("pink", 4)
        elif y <= 20 and x <= 6:
            col = C("pink", 3)
        elif y <= 23:
            col = C("pink", 2)
        else:
            col = C("pink", 1)
        set_px(img, x, y, col)
    outline_region(img, left_side_pts, C("ink", 0))
    put_points(img, [(3, 14), (4, 14), (3, 15), (4, 15)], C("pink", 5))
    put_points(img, [(4, 18), (5, 19), (5, 20)], C("pink", 4))

    right_side_pts = {(31 - x, y) for (x, y) in left_side_pts}
    for (x, y) in right_side_pts:
        if y <= 16 and x >= 25:
            col = C("pink", 3)
        elif y <= 19:
            col = C("pink", 2) if x <= 26 else C("pink", 1)
        elif y <= 22:
            col = C("rooftile", 1)
        else:
            col = C("ink", 1)
        set_px(img, x, y, col)
    outline_region(img, right_side_pts, C("ink", 0))
    put_points(img, [(27, 14), (28, 15)], C("pink", 4))
    put_points(img, [(26, 19), (26, 20)], C("pink", 2))

    # 4. Open 3/4 bowl interior filled with dark moist potting soil (visible through front notch!)
    soil_bowl_spans = {
        14: (8, 23),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (7, 24),
        20: (11, 20),
        21: (13, 18),
        22: (14, 17),
    }
    for y, (x0, x1) in soil_bowl_spans.items():
        for x in range(x0, x1 + 1):
            if y == 14 or x in (x0, x1):
                col = C("soil", 0)
            elif (x + y) % 5 == 0:
                col = C("soil", 2)
            else:
                col = C("soil", 1)
            set_px(img, x, y, col)
    # Granular soil highlights including inside the notched front rim area (y=19..21)
    put_points(
        img,
        [(9, 16), (10, 16), (12, 17), (19, 16), (21, 17), (14, 20), (16, 19)],
        C("soil", 3),
    )
    put_points(img, [(8, 17), (15, 20), (17, 20), (22, 16)], C("soil", 2))

    # 5. Crocus upright basal grass-like blades & central stem rooted in center soil (y=10..18)
    # Left outer blade
    put_points(img, [(13, 18), (12, 17), (12, 16), (11, 15), (11, 14), (10, 13)], C("foliage", 0))
    put_points(img, [(13, 17), (12, 15), (11, 13), (10, 12)], C("foliage", 4))
    set_px(img, 11, 13, C("foliage", 5))
    # Left inner blade
    put_points(img, [(14, 18), (14, 17), (13, 16), (13, 15), (13, 14), (12, 13), (12, 12)], C("foliage", 4))
    put_points(img, [(13, 13), (12, 11)], C("foliage", 5))
    set_px(img, 12, 10, C("foliage", 0))
    # Right inner blade
    put_points(img, [(17, 18), (17, 17), (18, 16), (18, 15), (18, 14), (19, 13), (19, 12)], C("foliage", 3))
    put_points(img, [(18, 13), (19, 11)], C("foliage", 4))
    set_px(img, 19, 10, C("foliage", 0))
    # Right outer blade
    put_points(img, [(18, 18), (19, 17), (19, 16), (20, 15), (20, 14), (21, 13)], C("foliage", 1))
    put_points(img, [(18, 17), (19, 15), (20, 13), (21, 12)], C("foliage", 3))
    set_px(img, 21, 12, C("foliage", 0))

    # Upright crocus stem & pale perianth tube rising straight up from (15..16, 18)
    for y in range(15, 19):
        set_px(img, 14, y, C("foliage", 0))
        set_px(img, 15, y, C("foliage", 5) if y <= 16 else C("foliage", 4))
        set_px(img, 16, y, C("foliage", 2))
        set_px(img, 17, y, C("foliage", 0))
    for y in range(12, 15):
        set_px(img, 14, y, C("foliage", 0))
        set_px(img, 15, y, C("straw", 5) if y <= 13 else C("moss", 4))
        set_px(img, 16, y, C("straw", 3) if y <= 13 else C("moss", 2))
        set_px(img, 17, y, C("foliage", 0))

    # 6. Front curled purple ceramic cabbage leaves with prominent center V-notch
    # Left front leaf sweeps from x=5..15, dipping sharply at x=13..15 (y=19->22)
    front_left_cols = {
        5: (19, 26),
        6: (18, 27),
        7: (17, 28),
        8: (17, 28),
        9: (17, 29),
        10: (17, 29),
        11: (17, 29),
        12: (18, 29),
        13: (19, 29),
        14: (21, 29),
        15: (22, 29),
    }
    front_left_pts = {
        (x, y)
        for x, (y0, y1) in front_left_cols.items()
        for y in range(y0, y1 + 1)
    }
    for x, (y0, y1) in front_left_cols.items():
        for y in range(y0, y1 + 1):
            dy = y - y0
            if dy <= 2:
                col = C("pink", 4)
            elif y <= 23:
                col = C("pink", 3) if x <= 10 else C("pink", 2)
            elif y <= 26:
                col = C("pink", 2) if x <= 9 else C("pink", 1)
            else:
                col = C("rooftile", 1)
            set_px(img, x, y, col)
    outline_region(img, front_left_pts, C("ink", 0))
    # Glossy ceramic glaze highlights & curved cabbage leaf veins on front-left leaf
    put_points(img, [(8, 18), (9, 18), (10, 18), (11, 18)], C("pink", 5))
    put_points(img, [(7, 18), (12, 19), (13, 20)], C("pink", 4))
    # Raised ceramic cabbage ribs
    put_points(img, [(13, 26), (12, 25), (11, 24), (10, 23), (9, 22)], C("pink", 3))
    put_points(img, [(11, 23), (10, 22), (8, 21)], C("pink", 4))
    put_points(img, [(11, 27), (10, 26), (9, 25), (8, 24), (7, 23)], C("pink", 3))

    # Right front leaf overlaps slightly at center base and rises out of V-notch (x=16..26)
    front_right_cols = {
        15: (24, 29),
        16: (22, 29),
        17: (21, 29),
        18: (19, 29),
        19: (18, 29),
        20: (17, 29),
        21: (17, 29),
        22: (17, 29),
        23: (17, 28),
        24: (17, 28),
        25: (18, 27),
        26: (19, 26),
    }
    front_right_pts = {
        (x, y)
        for x, (y0, y1) in front_right_cols.items()
        for y in range(y0, y1 + 1)
    }
    for x, (y0, y1) in front_right_cols.items():
        for y in range(y0, y1 + 1):
            dy = y - y0
            if dy <= 2 and x >= 17:
                col = C("pink", 3) if x <= 23 else C("pink", 2)
            elif y <= 23:
                col = C("pink", 2) if x <= 21 else C("pink", 1)
            elif y <= 26:
                col = C("pink", 1) if x <= 20 else C("rooftile", 1)
            else:
                col = C("ink", 1)
            set_px(img, x, y, col)
    outline_region(img, front_right_pts, C("ink", 0))
    # Soften inner overlap seam with plum outline & highlight lip
    put_points(img, [(16, 23), (15, 25), (15, 26), (15, 27)], C("pink", 0))
    put_points(img, [(20, 18), (21, 18), (22, 18)], C("pink", 4))
    put_points(img, [(21, 18)], C("pink", 5))
    put_points(img, [(17, 23), (16, 25), (18, 20), (19, 19)], C("pink", 3))
    # Raised ceramic cabbage ribs on front-right leaf
    put_points(img, [(18, 26), (19, 25), (20, 24), (21, 23), (22, 22)], C("pink", 2))
    put_points(img, [(20, 23), (21, 22)], C("pink", 3))
    put_points(img, [(20, 27), (21, 26), (22, 25), (23, 24)], C("pink", 2))

    # 7. Single upright yellow crocus goblet rising cleanly above the notched rim (y=1..11, x=11..20)
    crocus_rows = {
        2: (12, 19),
        3: (11, 20),
        4: (11, 20),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
        8: (12, 19),
        9: (12, 19),
        10: (13, 18),
        11: (14, 17),
    }
    crocus_pts = {
        (x, y)
        for y, (x0, x1) in crocus_rows.items()
        for x in range(x0, x1 + 1)
    }
    # Scalloped upper tepal tips
    crocus_pts.discard((15, 2))
    crocus_pts.discard((16, 2))
    for x in (13, 14, 17, 18):
        crocus_pts.add((x, 1))

    for (x, y) in crocus_pts:
        if y <= 4 and 14 <= x <= 17:
            # Concave inner back tepals of open 3/4 crocus cup
            col = C("yellow", 3) if x <= 15 else C("yellow", 2)
        elif x <= 13:
            col = C("yellow", 5) if y <= 6 else C("yellow", 4)
        elif x <= 16:
            col = C("yellow", 4) if y <= 9 else C("yellow", 3)
        elif x <= 18:
            col = C("yellow", 3) if y <= 7 else C("yellow", 2)
        else:
            col = C("yellow", 2) if y <= 6 else C("yellow", 1)
        set_px(img, x, y, col)

    outline_region(img, crocus_pts, C("yellow", 0))

    # Sculpt individual overlapping crocus petals + bright orange saffron stigma inside cup
    put_points(img, [(13, 2), (14, 2), (12, 3), (12, 4), (12, 5)], C("yellow", 5))
    put_points(img, [(17, 2), (18, 2), (18, 3)], C("yellow", 4))
    # Bright orange stigma peeking inside the open yellow cup
    set_px(img, 15, 4, C("orange", 4))
    set_px(img, 16, 4, C("orange", 3))
    set_px(img, 15, 3, C("yellow", 2))
    set_px(img, 16, 3, C("yellow", 2))
    # Front center upright petal lip & subtle petal overlap creases
    put_points(img, [(14, 5), (15, 5), (16, 5)], C("yellow", 5))
    put_points(img, [(14, 6), (15, 6), (14, 7), (15, 7), (14, 8)], C("yellow", 4))
    put_points(img, [(13, 6), (13, 7), (13, 8)], C("yellow", 2))
    put_points(img, [(17, 6), (17, 7), (17, 8)], C("yellow", 2))
    put_points(img, [(18, 7), (18, 8), (17, 9), (16, 10)], C("yellow", 1))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-ribbon-topiary", (32, 32), build_ribbon_topiary()),
        ("fa-garden-forked-carrot", (32, 16), build_forked_carrot()),
        ("fa-garden-red-cabbage-planter", (32, 32), build_red_cabbage_planter()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()