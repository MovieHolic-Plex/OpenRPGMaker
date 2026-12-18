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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def col(ramp, idx):
    return RAMPS[ramp][idx]


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img, x1, x2, y, rgba):
    if 0 <= y < img.height:
        xa = max(0, min(x1, x2))
        xb = min(img.width - 1, max(x1, x2))
        for x in range(xa, xb + 1):
            img.putpixel((x, y), rgba)


def mask_from_rows(row_dict):
    pts = set()
    for y, spans in row_dict.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def is_border(pt, mask):
    x, y = pt
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_squash_blossom_rosette():
    """32x16 px: Wide golden squash blossom with five pointed lobes above
    two sprawling green leaves and a thick curling stem."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque ground contact shadow
    hspan(img, 3, 10, 13, col("asphalt", 0))
    hspan(img, 5, 28, 14, col("asphalt", 0))
    hspan(img, 11, 17, 15, col("asphalt", 1))
    hspan(img, 20, 27, 15, col("asphalt", 1))
    draw.rectangle([28, 12, 29, 13], fill=col("asphalt", 0))

    # 2. Left sprawling 3-lobed green squash leaf (x=1..11, y=4..13)
    left_leaf = mask_from_rows({
        4: [(4, 6)],
        5: [(3, 8)],
        6: [(3, 10)],
        7: [(2, 11)],
        8: [(1, 11)],
        9: [(2, 11)],
        10: [(3, 11)],
        11: [(2, 10)],
        12: [(3, 9)],
        13: [(5, 7)],
    })
    for (x, y) in left_leaf:
        if is_border((x, y), left_leaf):
            put_px(img, x, y, col("foliage", 0))
        else:
            if x >= 8 and 6 <= y <= 11:
                c = col("foliage", 1)
            elif y <= 7 and x <= 6:
                c = col("foliage", 4)
            elif y <= 9 and x <= 7:
                c = col("foliage", 3)
            else:
                c = col("foliage", 2)
            put_px(img, x, y, c)
    # Left leaf veins & top-left highlights
    for vx, vy in ((3, 8), (4, 8), (5, 8), (6, 8), (7, 8), (5, 6), (6, 7), (5, 10)):
        put_px(img, vx, vy, col("foliage", 5))
    put_px(img, 4, 5, col("foliage", 5))
    put_px(img, 5, 7, col("foliage", 6))

    # 3. Right sprawling 3-lobed green squash leaf (x=17..27, y=1..10)
    right_leaf = mask_from_rows({
        1: [(21, 22)],
        2: [(19, 24)],
        3: [(18, 25)],
        4: [(17, 27)],
        5: [(17, 26)],
        6: [(17, 25)],
        7: [(17, 26)],
        8: [(18, 25)],
        9: [(19, 23)],
        10: [(20, 21)],
    })
    for (x, y) in right_leaf:
        if is_border((x, y), right_leaf):
            put_px(img, x, y, col("foliage", 0))
        else:
            if x <= 20 and 4 <= y <= 8:
                c = col("foliage", 1)
            elif y <= 4 and x <= 24:
                c = col("foliage", 4)
            elif y <= 6:
                c = col("foliage", 3)
            else:
                c = col("foliage", 2)
            put_px(img, x, y, c)
    for vx, vy in ((20, 5), (21, 5), (22, 5), (23, 4), (24, 4), (25, 4), (21, 3), (23, 7)):
        put_px(img, vx, vy, col("foliage", 5))
    put_px(img, 22, 2, col("foliage", 5))
    put_px(img, 22, 4, col("foliage", 6))

    # 4. Thick curling squash stem sweeping right and curling into a spiral hook (x=15..30, y=6..14)
    stem_core_top = [
        (15, 12), (16, 12), (17, 12), (18, 12), (19, 12), (20, 12),
        (21, 12), (22, 12), (23, 12), (24, 12), (25, 12), (26, 12),
        (27, 11), (28, 10), (28, 9), (28, 8), (27, 7), (26, 7), (25, 8),
    ]
    stem_core_bot = [
        (16, 13), (17, 13), (18, 13), (19, 13), (20, 13), (21, 13),
        (22, 13), (23, 13), (24, 13), (25, 13), (26, 13), (27, 12),
        (28, 11), (29, 10), (29, 9), (29, 8), (28, 7), (26, 8),
    ]
    stem_core = set(stem_core_top) | set(stem_core_bot)
    stem_full = set(stem_core)
    for (sx, sy) in list(stem_core):
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            stem_full.add((nx, ny))

    for (sx, sy) in stem_full:
        if (sx, sy) not in stem_core:
            put_px(img, sx, sy, col("foliage", 0))
    for (sx, sy) in stem_core_bot:
        put_px(img, sx, sy, col("foliage", 3) if sx < 26 else col("foliage", 2))
    for (sx, sy) in stem_core_top:
        if 18 <= sx <= 24 and sy == 12:
            put_px(img, sx, sy, col("foliage", 5))
        elif sx in (27, 28) and sy in (7, 8, 9):
            put_px(img, sx, sy, col("foliage", 5))
        else:
            put_px(img, sx, sy, col("foliage", 4))
    put_px(img, 20, 12, col("foliage", 6))
    put_px(img, 21, 12, col("foliage", 6))
    put_px(img, 27, 7, col("foliage", 6))

    # 5. Blossom front face: green calyx base + fluted golden-orange trumpet cup
    calyx = {(12, 13), (13, 13), (14, 13), (15, 13), (16, 13), (13, 12), (14, 12), (15, 12)}
    for (cx, cy) in calyx:
        put_px(img, cx, cy, col("foliage", 0))
    put_px(img, 13, 13, col("foliage", 3))
    put_px(img, 14, 13, col("foliage", 4))
    put_px(img, 15, 13, col("foliage", 2))

    cup_mask = mask_from_rows({
        9: [(10, 18)],
        10: [(10, 18)],
        11: [(10, 18)],
        12: [(11, 17)],
    })
    for (x, y) in cup_mask:
        if is_border((x, y), cup_mask):
            put_px(img, x, y, col("orange", 0))
        else:
            if x <= 12:
                put_px(img, x, y, col("orange", 3) if x % 2 == 1 else col("yellow", 2))
            elif x >= 16:
                put_px(img, x, y, col("orange", 1) if x == 17 else col("orange", 2))
            else:
                put_px(img, x, y, col("orange", 2))

    # 6. Wide 5-lobed golden blossom corolla top plane (3/4 foreshortened star)
    # Five unmistakable pointed tips: (9,1), (19,1), (5,6), (23,6), (14,12)
    corolla = mask_from_rows({
        1: [(9, 9), (19, 19)],
        2: [(8, 11), (17, 20)],
        3: [(8, 12), (16, 20)],
        4: [(9, 19)],
        5: [(6, 22)],
        6: [(5, 23)],
        7: [(6, 22)],
        8: [(8, 20)],
        9: [(11, 17)],
        10: [(12, 16)],
        11: [(13, 15)],
        12: [(14, 14)],
    })

    for (x, y) in corolla:
        if is_border((x, y), corolla):
            if x <= 14 and y <= 7:
                put_px(img, x, y, col("yellow", 0))
            else:
                put_px(img, x, y, col("orange", 0))
        else:
            # Directional top-left golden shading across the 5 petals
            if x + y <= 18:
                put_px(img, x, y, col("yellow", 4))
            elif x <= 15 and y <= 8:
                put_px(img, x, y, col("yellow", 3))
            elif x >= 18 or y >= 9:
                put_px(img, x, y, col("orange", 4) if (x + y) % 2 == 0 else col("yellow", 3))
            else:
                put_px(img, x, y, col("yellow", 3))

    # Raised bright petal ridges extending right into all 5 pointed lobe tips
    for px_x, px_y in ((9, 2), (10, 3), (11, 4), (6, 6), (7, 6), (8, 6), (9, 6), (10, 5)):
        put_px(img, px_x, px_y, col("yellow", 5))
    for px_x, px_y in ((19, 2), (18, 3), (17, 4), (22, 6), (21, 6), (20, 6), (19, 6)):
        put_px(img, px_x, px_y, col("yellow", 4))
    for px_x, px_y in ((14, 9), (14, 10), (14, 11)):
        put_px(img, px_x, px_y, col("yellow", 4))
    put_px(img, 13, 10, col("orange", 4))
    put_px(img, 15, 10, col("orange", 3))

    # Deep blossom throat hollow + upright golden stamen
    throat_rim = [(11, 6), (11, 7), (17, 6), (17, 7), (12, 5), (16, 5), (12, 8), (16, 8)]
    for tx, ty in throat_rim:
        put_px(img, tx, ty, col("orange", 3))
    for ty in range(5, 9):
        for tx in range(12, 17):
            if (tx in (12, 16)) and (ty in (5, 8)):
                continue
            if tx <= 13 and ty <= 7:
                put_px(img, tx, ty, col("orange", 1))
            elif ty == 8:
                put_px(img, tx, ty, col("orange", 3))
            else:
                put_px(img, tx, ty, col("orange", 2))

    # Central upright stamen catching top-left light
    put_px(img, 14, 7, col("orange", 3))
    put_px(img, 14, 6, col("orange", 5))
    put_px(img, 14, 5, col("yellow", 5))

    return img


def draw_garden_kneeler_with_arms():
    """32x32 px: Low ochre kneeling pad spanning two tall green U-shaped side grips,
    with a clear opening above the pad and broad feet below."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque ground contact shadow under the two broad feet
    hspan(img, 6, 10, 26, col("asphalt", 0))
    hspan(img, 4, 9, 27, col("asphalt", 0))
    hspan(img, 2, 9, 28, col("asphalt", 0))
    hspan(img, 2, 9, 29, col("asphalt", 0))
    hspan(img, 2, 8, 30, col("asphalt", 0))
    put_px(img, 1, 30, col("asphalt", 1))

    hspan(img, 21, 26, 26, col("asphalt", 0))
    hspan(img, 22, 28, 27, col("asphalt", 0))
    hspan(img, 22, 29, 28, col("asphalt", 0))
    hspan(img, 22, 30, 29, col("asphalt", 0))
    hspan(img, 23, 29, 30, col("asphalt", 0))
    put_px(img, 30, 30, col("asphalt", 1))

    # 2. Broad stabilizer feet below (3/4 perspective: top plane y=23..27, front face y=28..29)
    left_foot_top = mask_from_rows({
        23: [(6, 10)],
        24: [(5, 10)],
        25: [(3, 9)],
        26: [(1, 8)],
        27: [(1, 8)],
    })
    for (x, y) in left_foot_top:
        if is_border((x, y), left_foot_top) and y < 27:
            put_px(img, x, y, col("green", 0))
        elif x in (0, 1, 2, 7, 8) and y >= 26:
            # Molded dark non-slip end-caps on the broad front foot flange
            if x in (1, 8):
                put_px(img, x, y, col("asphalt", 0))
            else:
                put_px(img, x, y, col("asphalt", 3) if y == 26 else col("asphalt", 2))
        else:
            put_px(img, x, y, col("green", 4) if x <= 5 else col("green", 3))
    # Front face of left broad foot (y=28..29)
    for x in range(1, 9):
        if x in (1, 8):
            put_px(img, x, 28, col("asphalt", 0))
            put_px(img, x, 29, col("asphalt", 0))
        elif x in (2, 7):
            put_px(img, x, 28, col("asphalt", 1))
            put_px(img, x, 29, col("asphalt", 0))
        else:
            put_px(img, x, 28, col("green", 2) if x <= 4 else col("green", 1))
            put_px(img, x, 29, col("green", 0))

    right_foot_top = mask_from_rows({
        23: [(21, 25)],
        24: [(21, 26)],
        25: [(22, 28)],
        26: [(23, 30)],
        27: [(23, 30)],
    })
    for (x, y) in right_foot_top:
        if is_border((x, y), right_foot_top) and y < 27:
            put_px(img, x, y, col("green", 0))
        elif x in (23, 24, 29, 30) and y >= 26:
            if x in (23, 30):
                put_px(img, x, y, col("asphalt", 0))
            else:
                put_px(img, x, y, col("asphalt", 2) if y == 26 else col("asphalt", 1))
        else:
            put_px(img, x, y, col("green", 3) if x <= 26 else col("green", 2))
    # Front face of right broad foot (y=28..29)
    for x in range(23, 31):
        if x in (23, 30):
            put_px(img, x, 28, col("asphalt", 0))
            put_px(img, x, 29, col("asphalt", 0))
        elif x in (24, 29):
            put_px(img, x, 28, col("asphalt", 1))
            put_px(img, x, 29, col("asphalt", 0))
        else:
            put_px(img, x, 28, col("green", 1))
            put_px(img, x, 29, col("green", 0))

    # 3. Back vertical legs of both tall green U-shaped side grips
    for y in range(4, 25):
        # Left back tube (x=7..9)
        put_px(img, 7, y, col("green", 0))
        put_px(img, 8, y, col("green", 3) if y < 17 else col("green", 2))
        put_px(img, 9, y, col("green", 0))
        # Right back tube (x=22..24)
        put_px(img, 22, y, col("green", 0))
        put_px(img, 23, y, col("green", 2) if y < 17 else col("green", 1))
        put_px(img, 24, y, col("green", 0))

    # 4. Low ochre kneeling pad spanning between the two frames (y=17..26)
    # Green structural crossbar directly beneath the ochre foam cushion
    for x in range(4, 28):
        put_px(img, x, 26, col("green", 0) if x in (4, 27) or x >= 18 else col("green", 1))
    hspan(img, 5, 16, 25, col("green", 2))

    # Ochre kneeling pad top plane (trapezoid y=17..22 showing clear 3/4 top surface)
    pad_spans = {
        17: (8, 23),
        18: (7, 24),
        19: (6, 25),
        20: (6, 25),
        21: (5, 26),
        22: (4, 27),
    }
    for y, (x1, x2) in pad_spans.items():
        for x in range(x1, x2 + 1):
            if y == 17 or x in (x1, x2):
                put_px(img, x, y, col("yellow", 0))
            elif y == 18:
                put_px(img, x, y, col("yellow", 4) if x <= 19 else col("yellow", 3))
            elif y == 20 and (x1 + 2 <= x <= x2 - 2):
                # Subtle molded EVA foam kneeling pad rib groove
                put_px(img, x, y, col("rooftile", 4) if x <= 17 else col("yellow", 2))
            elif y == 21 and (x1 + 2 <= x <= x2 - 2):
                # Bright bevel highlight below the foam rib
                put_px(img, x, y, col("yellow", 4) if x <= 18 else col("rooftile", 5))
            elif y == 22:
                put_px(img, x, y, col("rooftile", 5) if x <= 17 else col("yellow", 3))
            else:
                if x <= 13:
                    put_px(img, x, y, col("yellow", 4))
                elif x <= 20:
                    put_px(img, x, y, col("yellow", 3))
                else:
                    put_px(img, x, y, col("rooftile", 5))
    # Top-left specular highlight on cushion corner
    put_px(img, 8, 18, col("orange", 5))
    put_px(img, 9, 18, col("orange", 5))

    # Front vertical cushion face of the low ochre pad (y=23..25)
    for x in range(4, 28):
        if x in (4, 27):
            put_px(img, x, 23, col("yellow", 0))
            put_px(img, x, 24, col("yellow", 0))
            put_px(img, x, 25, col("yellow", 0))
        else:
            put_px(img, x, 23, col("rooftile", 4) if x <= 16 else col("yellow", 2))
            put_px(img, x, 24, col("yellow", 2) if x <= 13 else col("yellow", 1))
            put_px(img, x, 25, col("yellow", 0))

    # 5. Front vertical legs and top U-arches of the two tall green side grips
    # Left front tube (x=2..4, y=6..27)
    for y in range(6, 28):
        put_px(img, 2, y, col("green", 0))
        put_px(img, 3, y, col("green", 4) if y < 22 else col("green", 3))
        put_px(img, 4, y, col("green", 0) if y < 26 else col("green", 1))
    # Frame pivot bolt on left front post
    put_px(img, 3, 23, col("steel", 5))

    # Left top U-arch connecting back leg (x=7..9, y=4) to front leg (x=2..4, y=6)
    # Leaves x=5..6, y=6..17 completely open so the inverted-U grip loop reads clearly
    hspan(img, 5, 8, 2, col("green", 0))
    put_px(img, 4, 3, col("green", 0))
    hspan(img, 5, 7, 3, col("green", 5))
    put_px(img, 8, 3, col("green", 4))
    put_px(img, 9, 3, col("green", 0))

    put_px(img, 3, 4, col("green", 0))
    put_px(img, 4, 4, col("green", 5))
    put_px(img, 5, 4, col("green", 4))
    put_px(img, 6, 4, col("green", 3))
    put_px(img, 7, 4, col("green", 2))
    put_px(img, 8, 4, col("green", 3))
    put_px(img, 9, 4, col("green", 0))

    put_px(img, 2, 5, col("green", 0))
    put_px(img, 3, 5, col("green", 5))
    put_px(img, 4, 5, col("green", 4))
    put_px(img, 5, 5, col("green", 1))
    put_px(img, 6, 5, col("green", 0))

    put_px(img, 4, 6, col("green", 2))
    put_px(img, 5, 6, col("green", 0))

    # Right front tube (x=27..29, y=6..27)
    for y in range(6, 28):
        put_px(img, 27, y, col("green", 0) if y < 26 else col("green", 1))
        put_px(img, 28, y, col("green", 3) if y < 22 else col("green", 2))
        put_px(img, 29, y, col("green", 0))
    # Frame pivot bolt on right front post
    put_px(img, 28, 23, col("steel", 4))

    # Right top U-arch connecting back leg (x=22..24, y=4) to front leg (x=27..29, y=6)
    # Leaves x=25..26, y=6..17 open inside the right U-shaped grip
    hspan(img, 23, 26, 2, col("green", 0))
    put_px(img, 22, 3, col("green", 0))
    put_px(img, 23, 3, col("green", 4))
    hspan(img, 24, 26, 3, col("green", 4))
    put_px(img, 27, 3, col("green", 0))

    put_px(img, 22, 4, col("green", 0))
    put_px(img, 23, 4, col("green", 3))
    put_px(img, 24, 4, col("green", 2))
    put_px(img, 25, 4, col("green", 3))
    put_px(img, 26, 4, col("green", 4))
    put_px(img, 27, 4, col("green", 3))
    put_px(img, 28, 4, col("green", 0))

    put_px(img, 25, 5, col("green", 0))
    put_px(img, 26, 5, col("green", 1))
    put_px(img, 27, 5, col("green", 3))
    put_px(img, 28, 5, col("green", 2))
    put_px(img, 29, 5, col("green", 0))

    put_px(img, 26, 6, col("green", 0))
    put_px(img, 27, 6, col("green", 2))

    return img


def draw_heart_leaf(img, cx, cy, angle_deg, length, half_width, lobe_back, squash_y=1.0, pot_pixels=None):
    """Draws a crisp cordate (heart-shaped) purple sweet potato leaf with basal V-cleft,
    sharp pointed apex, ink[0] outline, central midrib vein, and top-left shading."""
    rad = math.radians(angle_deg)
    dx = math.cos(rad)
    dy = math.sin(rad)
    px_dir = -dy
    py_dir = dx

    bound = int(math.ceil(max(length, half_width + lobe_back) + 3))
    mask = set()
    uv_map = {}

    shoulder_u = 0.18 * length
    for y in range(int(cy - bound), int(cy + bound + 1)):
        for x in range(int(cx - bound), int(cx + bound + 1)):
            if not (0 <= x < img.width and 0 <= y < img.height):
                continue
            rx = x - cx
            ry = (y - cy) / squash_y
            u = rx * dx + ry * dy
            v = rx * px_dir + ry * py_dir
            t = abs(v) / half_width
            if t <= 1.0:
                u_back = -lobe_back * math.sin(math.pi * min(1.0, t / 0.88)) + shoulder_u * (t * t)
                u_front = length - (length - shoulder_u) * (t ** 0.82)
                if u_back <= u <= u_front:
                    mask.add((x, y))
                    uv_map[(x, y)] = (u, v)

    # Enforce distinct V-notch cleft between the two basal heart lobes
    for step in (0.55, 1.25, 1.85):
        nx = int(round(cx - dx * step))
        ny = int(round(cy - dy * step * squash_y))
        mask.discard((nx, ny))

    # Enforce crisp 1px pointed apex
    tip_x = int(round(cx + dx * length))
    tip_y = int(round(cy + dy * length * squash_y))
    pre_x = int(round(cx + dx * (length - 1.05)))
    pre_y = int(round(cy + dy * (length - 1.05) * squash_y))
    for (mx, my) in list(mask):
        u_val, v_val = uv_map[(mx, my)]
        if u_val > length - 0.55 and abs(v_val) >= 0.75 and (mx, my) != (tip_x, tip_y):
            mask.discard((mx, my))
    if 0 <= tip_x < img.width and 0 <= tip_y < img.height:
        mask.add((tip_x, tip_y))
        uv_map[(tip_x, tip_y)] = (length, 0.0)
    if 0 <= pre_x < img.width and 0 <= pre_y < img.height:
        mask.add((pre_x, pre_y))
        uv_map[(pre_x, pre_y)] = (length - 1.05, 0.0)

    # Material-aware (+1, +1) drop shadow onto underlying pot or lower leaves
    for (x, y) in mask:
        sx, sy = x + 1, y + 1
        if (sx, sy) not in mask and 0 <= sx < img.width and 0 <= sy < img.height:
            cur = img.getpixel((sx, sy))
            if cur[3] == 255:
                if pot_pixels is not None and (sx, sy) in pot_pixels:
                    put_px(img, sx, sy, col("straw", 1))
                else:
                    put_px(img, sx, sy, col("ink", 0))

    # Render leaf outline and 5-shade purple blade + midrib vein
    purple_ramp = [
        col("pink", 0),      # #3c1c38 dark purple-plum
        col("rooftile", 1),  # #562945 deep aubergine
        col("pink", 1),      # #6a3050 rich royal purple
        col("pink", 2),      # #984c6a sunlit mauve-purple
        col("pink", 3),      # #c47088 orchid sheen / vein highlight
    ]

    for (x, y) in mask:
        if is_border((x, y), mask):
            put_px(img, x, y, col("ink", 0))
        else:
            u_val, v_val = uv_map.get((x, y), (0.0, 0.0))
            norm = max(1.0, half_width + length * 0.35)
            light = (-0.65 * (x - cx) - 0.75 * (y - cy)) / norm
            if u_val < 0.35 * length and (x - cx) + (y - cy) < 1.5:
                light += 0.28
            if squash_y < 0.85:
                # Ground leaf faces upward toward sky light
                light += 0.18

            if light > 0.36:
                s_idx = 4
            elif light > 0.08:
                s_idx = 3
            elif light > -0.22:
                s_idx = 2
            elif light > -0.50:
                s_idx = 1
            else:
                s_idx = 0

            # Central midrib vein
            if 0.5 <= u_val <= length - 1.7 and abs(v_val) <= 0.54:
                s_idx = min(4, s_idx + 1)

            put_px(img, x, y, purple_ramp[s_idx])

    # Ensure rich purple reaches right behind the 1px pointed tip
    if (pre_x, pre_y) in mask and (pre_x, pre_y) != (tip_x, tip_y):
        nbrs = sum(
            1 for nx, ny in ((pre_x - 1, pre_y), (pre_x + 1, pre_y), (pre_x, pre_y - 1), (pre_x, pre_y + 1))
            if (nx, ny) in mask
        )
        if nbrs >= 3:
            put_px(img, pre_x, pre_y, purple_ramp[2])


def draw_purple_sweet_potato_vine():
    """32x32 px: Large purple heart-shaped leaves cascade down one side of
    a pale yellow pot, with one pointed leaf resting on the ground."""
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows under the pot base and under the resting ground leaf
    for y in range(25, 29):
        for x in range(4, 17):
            dx = (x - 9.8) / 6.0
            dy = (y - 26.6) / 1.8
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col("asphalt", 0))
    hspan(img, 17, 29, 29, col("asphalt", 0))
    hspan(img, 19, 30, 30, col("ink", 0))
    hspan(img, 18, 29, 28, col("asphalt", 0))

    # 2. Pale yellow ceramic pot in strict 3/4 top-down view (left/center: x=1..18, y=5..26)
    # Top rim plane occupies y=5..12 (8px out of 22px pot height = 36% top plane)
    pot_cx = 9.5
    pot_pixels = set()

    # Tapered lower body of pale yellow pot (y=12..26) with curved elliptical 3/4 base
    body_mask = set()
    for y in range(12, 27):
        t = (y - 12.0) / 13.0
        half_w = 7.4 - 2.1 * min(1.0, t)
        for x in range(1, 19):
            nx = (x - pot_cx) / half_w
            if abs(nx) <= 1.0:
                bot_curve = 24.4 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y <= bot_curve:
                    body_mask.add((x, y))

    # Rolled ceramic collar lip (x=1..18, y=5..14)
    rim_cx, rim_cy = 9.5, 8.6
    rim_rx, rim_ry = 8.4, 3.2
    collar_mask = set()
    top_rim_mask = set()
    for y in range(5, 15):
        for x in range(1, 19):
            dx = (x - rim_cx) / rim_rx
            dy_top = (y - rim_cy) / rim_ry
            if dx * dx + dy_top * dy_top <= 1.0:
                top_rim_mask.add((x, y))
                collar_mask.add((x, y))
            elif abs(dx) <= 1.0 and y >= rim_cy:
                collar_bot = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx * dx)) + 2.1
                if y <= collar_bot:
                    collar_mask.add((x, y))

    full_pot_mask = body_mask | collar_mask

    # Render pot lower body with cylindrical top-left lighting & wheel-thrown glaze bands
    for (x, y) in body_mask:
        if is_border((x, y), full_pot_mask):
            put_px(img, x, y, col("straw", 0))
        else:
            pot_pixels.add((x, y))
            t = (y - 12.0) / 13.0
            half_w = 7.4 - 2.1 * min(1.0, t)
            nx = (x - pot_cx) / half_w

            # Cast shadow directly beneath the rolled collar lip
            collar_bot = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - rim_cx) / rim_rx) ** 2))) + 2.1
            if y <= collar_bot + 1.1:
                put_px(img, x, y, col("straw", 2) if nx < 0.2 else col("straw", 1))
            elif -0.52 <= nx <= -0.32 and y <= 23:
                put_px(img, x, y, col("cream", 6))
            elif -0.75 <= nx <= -0.05:
                put_px(img, x, y, col("yellow", 5) if y % 4 != 0 else col("cream", 5))
            elif nx < -0.75:
                put_px(img, x, y, col("yellow", 4))
            elif nx <= 0.35:
                put_px(img, x, y, col("straw", 5) if y % 3 != 0 else col("cream", 4))
            elif nx <= 0.68:
                put_px(img, x, y, col("straw", 4))
            else:
                put_px(img, x, y, col("straw", 2))

    # Render rolled collar lip (front face + top elliptical rim)
    for (x, y) in collar_mask:
        if is_border((x, y), collar_mask) and (x, y) not in top_rim_mask:
            put_px(img, x, y, col("straw", 0))
        elif is_border((x, y), full_pot_mask):
            put_px(img, x, y, col("straw", 0))
        else:
            pot_pixels.add((x, y))
            nx = (x - rim_cx) / rim_rx
            if (x, y) in top_rim_mask:
                # Top plane of pale yellow ceramic rim
                if nx < -0.25:
                    put_px(img, x, y, col("cream", 6))
                elif nx < 0.35:
                    put_px(img, x, y, col("yellow", 5))
                else:
                    put_px(img, x, y, col("straw", 5))
            else:
                # Front vertical curve of collar lip
                if -0.55 <= nx <= -0.28:
                    put_px(img, x, y, col("cream", 6))
                elif nx < 0.15:
                    put_px(img, x, y, col("yellow", 5))
                elif nx < 0.55:
                    put_px(img, x, y, col("straw", 4))
                else:
                    put_px(img, x, y, col("straw", 2))

    # Dark potting soil inside the elliptical top opening (x=3..16, y=6..11)
    soil_rx, soil_ry = 6.4, 2.0
    soil_mask = set()
    for y in range(6, 12):
        for x in range(3, 17):
            dx = (x - rim_cx) / soil_rx
            dy = (y - (rim_cy + 0.2)) / soil_ry
            if dx * dx + dy * dy <= 1.0:
                soil_mask.add((x, y))
                pot_pixels.discard((x, y))

    for (x, y) in soil_mask:
        if is_border((x, y), soil_mask) and y <= 8:
            put_px(img, x, y, col("soil", 0))
        else:
            # Inner top-left shadow from pot rim + granular soil clumps
            if x <= 6 or y == 7:
                put_px(img, x, y, col("soil", 0) if (x + y) % 2 == 0 else col("soil", 1))
            else:
                shade = 2 if (x * 3 + y * 5) % 4 != 0 else 3
                put_px(img, x, y, col("soil", shade))

    # 3. Cascading vine stems arching out of the right side of the soil down to the ground
    stem_pts = [
        (11, 8), (12, 8), (13, 8), (14, 9), (15, 9), (16, 10),
        (17, 11), (18, 13), (19, 15), (19, 17), (19, 19),
        (19, 21), (19, 23), (19, 25), (20, 26), (21, 27),
    ]
    for sx, sy in stem_pts:
        put_px(img, sx - 1, sy, col("ink", 0))
        put_px(img, sx + 1, sy, col("ink", 0))
    for sx, sy in stem_pts:
        put_px(img, sx, sy, col("pink", 1) if sy % 2 == 0 else col("foliage", 2))

    # 4. Large purple heart-shaped leaves cascading down the right side + one on the ground
    # Leaf A: Crown leaf arching up-left from soil (leaves pot's left side & base clear)
    draw_heart_leaf(
        img, cx=10.5, cy=6.6, angle_deg=-108, length=5.5,
        half_width=3.7, lobe_back=1.8, squash_y=0.92, pot_pixels=pot_pixels
    )

    # Leaf B: Upper-right heart leaf spilling over the upper-right rim
    draw_heart_leaf(
        img, cx=16.6, cy=6.8, angle_deg=16, length=8.6,
        half_width=4.3, lobe_back=2.2, squash_y=0.95, pot_pixels=pot_pixels
    )

    # Leaf C: Lower-right cascading heart leaf near lower pot wall
    draw_heart_leaf(
        img, cx=18.2, cy=17.2, angle_deg=96, length=7.8,
        half_width=4.2, lobe_back=2.0, squash_y=1.0, pot_pixels=pot_pixels
    )

    # Leaf D: Wide mid-right cascading heart leaf reaching out right
    draw_heart_leaf(
        img, cx=20.8, cy=12.4, angle_deg=38, length=8.8,
        half_width=4.6, lobe_back=2.3, squash_y=0.98, pot_pixels=pot_pixels
    )

    # Leaf E: Hero foreground large heart-shaped leaf draping down the right side of the pot
    draw_heart_leaf(
        img, cx=15.0, cy=10.5, angle_deg=86, length=9.2,
        half_width=4.8, lobe_back=2.5, squash_y=1.0, pot_pixels=pot_pixels
    )

    # Leaf F: One pointed heart-shaped leaf resting flat on the ground beside the pot
    draw_heart_leaf(
        img, cx=20.2, cy=26.6, angle_deg=5, length=9.6,
        half_width=3.8, lobe_back=2.0, squash_y=0.72, pot_pixels=pot_pixels
    )
    # Trailing stem petiole connecting cleanly into the ground leaf's cleft
    put_px(img, 19, 25, col("ink", 0))
    put_px(img, 19, 26, col("pink", 2))
    put_px(img, 20, 26, col("pink", 2))
    put_px(img, 18, 26, col("ink", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-squash-blossom-rosette", (32, 16), draw_squash_blossom_rosette()),
        ("fa-garden-kneeler-with-arms", (32, 32), draw_garden_kneeler_with_arms()),
        ("fa-purple-sweet-potato-vine", (32, 32), draw_purple_sweet_potato_vine()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()