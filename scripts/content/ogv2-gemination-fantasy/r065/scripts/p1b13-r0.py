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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for cols in P.values() for rgba in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def in_ellipse(x, y, cx, cy, rx, ry):
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return dx * dx + dy * dy <= 1.0


def is_border_4(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_barley_ear(img, x0, y0, slope_y):
    straw = P["straw"]
    yellow = P["yellow"]
    ear_mask = set()
    length = 7
    for i in range(length):
        x = x0 + i
        cy = y0 + slope_y * (i / max(1, length - 1))
        if i in (0, length - 1):
            half_h = 1.3
        elif i in (1, length - 2):
            half_h = 2.1
        else:
            half_h = 2.35
        for y in range(int(math.floor(cy - half_h)), int(math.ceil(cy + half_h)) + 1):
            if abs(y - cy) <= half_h:
                ear_mask.add((x, y))

    for (x, y) in ear_mask:
        i = x - x0
        cy = y0 + slope_y * (i / max(1, length - 1))
        if is_border_4(ear_mask, x, y):
            put(img, x, y, straw[0])
        else:
            rel_y = y - cy
            if rel_y < -0.4:
                col = straw[5] if (i % 2 == 0) else yellow[4]
            elif rel_y <= 0.45:
                col = yellow[3] if (i % 2 == 1) else straw[3]
            else:
                col = yellow[2] if (i % 2 == 0) else straw[2]
            put(img, x, y, col)

    tip_x = x0 + length - 1
    tip_y = int(round(y0 + slope_y))
    awn_dir = -1 if slope_y < -0.5 else (1 if slope_y > 0.5 else 0)
    put(img, tip_x + 1, tip_y - 1 + awn_dir, straw[4])
    put(img, tip_x + 2, tip_y - 1 + awn_dir, straw[2])
    put(img, tip_x + 1, tip_y, straw[5])
    put(img, tip_x + 2, tip_y + awn_dir, straw[3])
    put(img, tip_x + 1, tip_y + 1 + awn_dir, straw[2])


def build_pewter_tankard_planter():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = P["steel"]
    soil = P["soil"]
    moss = P["moss"]
    foliage = P["foliage"]
    ink = P["ink"]
    asphalt = P["asphalt"]

    # 1. Soft stepped contact shadow under broad handle, tilted rim, and lower grain
    fill_ellipse(img, 10.8, 27.8, 6.6, 1.9, asphalt[1])
    fill_ellipse(img, 10.8, 27.6, 5.2, 1.4, asphalt[0])
    fill_ellipse(img, 10.8, 27.4, 3.8, 1.0, ink[0])
    fill_ellipse(img, 20.5, 24.4, 4.2, 1.7, asphalt[1])
    fill_ellipse(img, 20.2, 24.0, 2.8, 1.1, ink[0])

    # 2. Broad pewter D-strap handle underneath propping the tipped tankard
    handle_rows = {
        20: list(range(5, 8)) + list(range(14, 17)),
        21: list(range(4, 8)) + list(range(14, 17)),
        22: list(range(4, 8)) + list(range(14, 19)),
        23: list(range(4, 8)) + list(range(14, 19)),
        24: list(range(5, 9)) + list(range(13, 18)),
        25: list(range(5, 17)),
        26: list(range(6, 16)),
        27: list(range(7, 15)),
    }
    handle_mask = {(x, y) for y, xs in handle_rows.items() for x in xs}
    for (x, y) in handle_mask:
        if y > 20 and is_border_4(handle_mask, x, y):
            put(img, x, y, steel[0])
        else:
            if x <= 7:
                put(img, x, y, steel[4] if x == 5 else steel[3])
            elif y == 25:
                # 3/4 top inner surface of broad handle strap catching light through the loop
                put(img, x, y, steel[4] if x <= 10 else steel[3])
            elif y == 26:
                put(img, x, y, steel[2] if x <= 11 else steel[1])
            else:
                if x == 17 and y == 22:
                    put(img, x, y, steel[4])
                elif x >= 16:
                    put(img, x, y, steel[2])
                else:
                    put(img, x, y, steel[3] if y <= 22 else steel[2])

    # 3. Tipped pewter tankard body (flared base, tapered barrel, mid-hoop, mouth collar)
    barrel_mask = set()
    col_bounds = {}
    for x in range(2, 20):
        cy = 16.0 - 0.10 * (x - 3)
        if x == 2:
            ry = 4.2
        elif x in (3, 4):
            ry = 6.3
        elif x <= 17:
            ry = 5.8 - 0.03 * (x - 5) + (0.55 if x in (10, 11) else 0.0)
        else:
            ry = 6.2
        top = int(round(cy - ry))
        bot = int(round(cy + ry))
        col_bounds[x] = (top, bot)
        for y in range(top, bot + 1):
            barrel_mask.add((x, y))

    for y in range(7, 23):
        for x in range(17, 23):
            if in_ellipse(x, y, 19.5, 14.5, 2.7, 6.4):
                barrel_mask.add((x, y))

    for (x, y) in barrel_mask:
        if is_border_4(barrel_mask, x, y):
            put(img, x, y, steel[0])
            continue
        top, bot = col_bounds.get(x, (8, 21))
        v = (y - top) / max(1.0, float(bot - top))
        if v < 0.18:
            idx = 4
        elif v < 0.36:
            idx = 6 if (0.23 <= v <= 0.31 and x <= 15) else 5
        elif v < 0.55:
            idx = 4
        elif v < 0.74:
            idx = 3
        elif v < 0.89:
            idx = 2
        else:
            idx = 1

        # Raised pewter foot molding (x=3..4) and mid-rib band (x=10..11)
        if x in (3, 10) and 0.15 <= v <= 0.78:
            idx = min(6, idx + 1)
        elif x in (5, 12) and 0.15 <= v <= 0.88:
            idx = max(1, idx - 1)

        # Subtle weathered pewter texture
        if (x * 7 + y * 13) % 19 == 0 and 0.38 <= v <= 0.75:
            idx = max(1, idx - 1)
        put(img, x, y, steel[idx])

    # Prominent hammered dent on upper-front pewter barrel (x=12..16, y=10..15)
    dent_pixels = {
        (13, 10): steel[2], (14, 10): steel[2],
        (12, 11): steel[1], (13, 11): steel[0], (14, 11): steel[1], (15, 11): steel[2],
        (12, 12): steel[1], (13, 12): steel[2], (14, 12): steel[2], (15, 12): steel[4], (16, 12): steel[5],
        (12, 13): steel[2], (13, 13): steel[3], (14, 13): steel[4], (15, 13): steel[6], (16, 13): steel[5],
        (13, 14): steel[5], (14, 14): steel[6], (15, 14): steel[5], (16, 14): steel[2],
        (14, 15): steel[2], (15, 15): steel[2],
    }
    for (dx, dy), col in dent_pixels.items():
        if (dx, dy) in barrel_mask and not is_border_4(barrel_mask, dx, dy):
            put(img, dx, dy, col)

    # Mouth rim bevel around the elliptical opening
    for y in range(8, 22):
        for x in range(17, 23):
            if in_ellipse(x, y, 19.5, 14.5, 2.7, 6.4) and not in_ellipse(x, y, 19.8, 14.6, 1.85, 4.9):
                if is_border_4(barrel_mask, x, y):
                    put(img, x, y, steel[0])
                elif y <= 12 and x <= 20:
                    put(img, x, y, steel[6] if y <= 10 else steel[5])
                elif y <= 16:
                    put(img, x, y, steel[4])
                else:
                    put(img, x, y, steel[2])

    # 4. Rich clumpy soil packed inside tankard mouth and bulging slightly out
    soil_mask = set()
    for y in range(9, 23):
        for x in range(18, 24):
            if (
                in_ellipse(x, y, 19.8, 14.6, 1.85, 4.85)
                or in_ellipse(x, y, 20.6, 15.2, 1.8, 3.9)
                or (20 <= x <= 22 and 19 <= y <= 21 and (x + y) <= 42)
            ):
                soil_mask.add((x, y))

    for (x, y) in soil_mask:
        # Outline exposed right/bottom soil edges or deep top-inner rim crevice
        exposed = any(
            (nx, ny) not in soil_mask and (nx, ny) not in barrel_mask
            for nx, ny in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1))
        )
        if exposed or y <= 10:
            put(img, x, y, soil[0])
        else:
            clump = (x * 5 + y * 3) % 4
            if y <= 13:
                put(img, x, y, soil[4] if clump in (0, 1) else soil[3])
            elif y <= 17:
                put(img, x, y, soil[3] if clump == 0 else (soil[2] if clump in (1, 2) else soil[1]))
            else:
                put(img, x, y, soil[2] if clump == 0 else soil[1])

    # Tiny spilled soil crumbs on ground below tilted mouth
    put(img, 22, 24, soil[3])
    put(img, 22, 25, soil[0])
    put(img, 24, 25, soil[0])

    # 5. Small sprouting barley leaves & stems emerging sideways from the soil
    upper_leaf = [
        (19, 10, moss[2]), (18, 9, moss[3]), (17, 8, moss[4]), (16, 7, foliage[5]),
        (18, 10, moss[0]), (17, 9, moss[0]), (16, 8, moss[0]), (15, 7, moss[0]),
    ]
    lower_leaf = [
        (20, 19, moss[2]), (21, 20, moss[3]), (21, 21, moss[3]), (20, 22, moss[2]),
        (20, 20, moss[0]), (22, 21, moss[0]), (21, 22, moss[0]), (20, 23, moss[0]),
    ]
    for lx, ly, col in upper_leaf + lower_leaf:
        put(img, lx, ly, col)

    # Three stems fanning sideways from the mouth soil into three plump barley heads
    stems = [
        # Top stem
        [(20, 12, moss[3]), (21, 10, moss[4]), (22, 9, moss[4]), (20, 13, moss[0]), (21, 11, moss[1]), (22, 10, moss[0])],
        # Middle stem
        [(21, 14, moss[4]), (22, 14, moss[4]), (23, 14, moss[3]), (21, 15, moss[0]), (22, 15, moss[0])],
        # Bottom stem
        [(20, 17, moss[3]), (21, 18, moss[3]), (22, 19, moss[3]), (20, 18, moss[0]), (21, 19, moss[0]), (22, 20, moss[0])],
    ]
    for st in stems:
        for sx, sy, col in st:
            put(img, sx, sy, col)

    # Three plump golden barley heads (cleanly separated vertically)
    draw_barley_ear(img, 22, 7.6, -2.2)
    draw_barley_ear(img, 23, 14.0, 0.0)
    draw_barley_ear(img, 22, 20.2, 1.8)

    return img


def build_lidded_mustard_crock():
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = P["yellow"]
    orange = P["orange"]
    rooftile = P["rooftile"]
    stone = P["stone"]
    wood = P["wood"]
    ink = P["ink"]
    asphalt = P["asphalt"]

    # 1. Contact shadow beneath squat crock + overhanging heavy stone lid shadow
    fill_ellipse(img, 14.0, 27.6, 10.6, 2.5, asphalt[1])
    fill_ellipse(img, 22.0, 27.6, 6.2, 2.0, asphalt[1])
    fill_ellipse(img, 14.2, 27.5, 9.0, 1.9, asphalt[0])
    fill_ellipse(img, 14.0, 27.4, 7.2, 1.3, ink[0])

    # 2. Squat mustard-yellow ceramic crock (centered at cx=13.5)
    cx = 13.5
    crock_mask = set()
    belly_rx = {
        12: 9.8,
        13: 9.3,
        14: 9.5,
        15: 10.2,
        16: 10.6,
        17: 10.9,
        18: 11.0,
        19: 11.0,
        20: 10.9,
        21: 10.7,
        22: 10.3,
        23: 9.8,
        24: 9.1,
        25: 8.3,
        26: 7.9,
        27: 6.8,
        28: 4.5,
    }
    for y, rx in belly_rx.items():
        x0 = int(math.ceil(cx - rx))
        x1 = int(math.floor(cx + rx))
        for x in range(x0, x1 + 1):
            crock_mask.add((x, y))

    # Top rolled rim ellipse of crock
    for y in range(7, 16):
        for x in range(3, 25):
            if in_ellipse(x, y, cx, 11.2, 10.2, 4.3):
                crock_mask.add((x, y))

    # Squat stoneware lug handles on left and right
    lug_left = {(1, 16), (1, 17), (1, 18), (2, 15), (2, 16), (2, 17), (2, 18), (2, 19), (3, 15), (3, 19)}
    lug_right = {(24, 16), (24, 20), (25, 16), (25, 17), (25, 18), (25, 19), (25, 20), (26, 17), (26, 18), (26, 19)}
    full_crock = crock_mask | lug_left | lug_right

    for (x, y) in full_crock:
        if is_border_4(full_crock, x, y):
            put(img, x, y, yellow[0])
            continue

        if (x, y) in lug_left:
            put(img, x, y, yellow[4] if y <= 16 else yellow[3])
            continue
        if (x, y) in lug_right:
            put(img, x, y, yellow[1])
            continue

        rx = belly_rx.get(y, 10.0)
        u = (x - (cx - rx)) / max(1.0, 2.0 * rx)
        v = (y - 12.0) / 16.0

        # Base 3/4 stoneware shading (top-left light)
        if u < 0.28 and v < 0.58:
            idx = 5 if (0.14 <= u <= 0.25 and 0.18 <= v <= 0.44) else 4
        elif u < 0.48 and v < 0.74:
            idx = 4 if (u < 0.38 and v < 0.45) else 3
        elif u < 0.74 and v < 0.84:
            idx = 3 if v < 0.62 else 2
        elif u < 0.88:
            idx = 2
        else:
            idx = 1

        # Decorative incised stoneware belly band curving in 3/4 view
        groove_y = int(round(19.2 + 1.4 * math.sin(math.pi * min(1.0, max(0.0, u)))))
        if y == groove_y:
            idx = max(1, idx - 1)
        elif y == groove_y + 1 and 0.12 <= u <= 0.68:
            idx = min(5, idx + 1)

        # Foot ring step near base
        if y == 26 and 0.2 <= u <= 0.8:
            idx = max(1, idx - 1)

        # Cast shadow on upper-right shoulder under overhanging stone lid
        if x >= 15 and 12 <= y <= 17:
            idx = 1 if (x >= 17 and y <= 16) else min(idx, 2)

        put(img, x, y, yellow[idx])

    # Rolled ceramic top rim shading
    rim_outer = {(x, y) for y in range(7, 16) for x in range(3, 25) if in_ellipse(x, y, cx, 11.2, 10.2, 4.3)}
    mouth_inner = {(x, y) for y in range(8, 15) for x in range(5, 23) if in_ellipse(x, y, cx, 11.5, 7.8, 3.0)}
    rim_ring = rim_outer - mouth_inner

    for (x, y) in rim_ring:
        if is_border_4(full_crock, x, y):
            put(img, x, y, yellow[0])
        elif any((nx, ny) in mouth_inner for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
            # Crisp inner rim lip outline
            put(img, x, y, yellow[0] if y <= 11 else yellow[2])
        else:
            if x <= 12 and y <= 11:
                put(img, x, y, yellow[5] if (5 <= x <= 9 and y <= 10) else yellow[4])
            elif y >= 13 and x <= 16:
                put(img, x, y, yellow[4] if x <= 11 else yellow[3])
            else:
                put(img, x, y, yellow[3] if x <= 16 else yellow[2])

    # 3. Thick swirled ochre paste exposed inside open left/front half of crock mouth
    for (x, y) in mouth_inner:
        swirl = ((x - 7) * 3 + (y - 9) * 5) % 6
        if y <= 9 or x <= 6:
            col = orange[2]
        elif (x, y) in ((9, 11), (10, 11)):
            col = orange[5]
        elif (x, y) in ((8, 11), (9, 10), (10, 10), (11, 11), (12, 12), (9, 13), (10, 13), (13, 13)):
            col = orange[4]
        elif swirl in (0, 1):
            col = orange[3]
        elif swirl in (2, 3):
            col = rooftile[4]
        else:
            col = orange[2]
        put(img, x, y, col)

    # Small dab of ochre paste on front-left rim lip
    put(img, 11, 14, orange[3])
    put(img, 10, 14, orange[4])

    # 4. Heavy stone lid pushed halfway aside to upper-right (overhanging right side)
    lx, ly_top = 20.5, 8.2
    lrx, lry = 9.2, 3.8
    slab_h = 3.0
    lid_top_mask = set()
    lid_full_mask = set()
    for y in range(3, 17):
        for x in range(10, 31):
            if in_ellipse(x, y, lx, ly_top, lrx, lry):
                lid_top_mask.add((x, y))
                lid_full_mask.add((x, y))
            elif in_ellipse(x, y, lx, ly_top + slab_h, lrx, lry):
                lid_full_mask.add((x, y))
            elif (lx - lrx) <= x <= (lx + lrx):
                dx = (x - lx) / lrx
                if abs(dx) <= 1.0:
                    yt = ly_top + lry * math.sqrt(1.0 - dx * dx)
                    if ly_top <= y <= yt + slab_h:
                        lid_full_mask.add((x, y))

    # Deep shadow cast by shifted stone lid onto the exposed ochre paste below-left of it
    for (x, y) in mouth_inner:
        if (x, y) not in lid_full_mask:
            if (x + 1, y - 1) in lid_full_mask or (x + 1, y) in lid_full_mask or (x, y - 1) in lid_full_mask:
                put(img, x, y, orange[0])
            elif (x + 2, y - 1) in lid_full_mask or (x + 1, y - 2) in lid_full_mask:
                put(img, x, y, orange[1])

    for (x, y) in lid_full_mask:
        if is_border_4(lid_full_mask, x, y):
            put(img, x, y, stone[0])
            continue

        u = (x - (lx - lrx)) / (2.0 * lrx)
        if (x, y) in lid_top_mask:
            # Front bevel rim between flat stone top and thick vertical stone edge
            is_front_bevel = (x, y + 1) not in lid_top_mask
            if is_front_bevel:
                idx = 6 if u < 0.32 else (5 if u < 0.68 else 4)
            else:
                if u < 0.34 and y <= 7:
                    idx = 6
                elif u < 0.60:
                    idx = 5
                else:
                    idx = 4
                # Natural speckled stone grain
                if (x * 11 + y * 7) % 13 == 0:
                    idx = max(3, idx - 1)
                elif (x * 5 + y * 9) % 17 == 0:
                    idx = min(6, idx + 1)
            put(img, x, y, stone[idx])
        else:
            # Thick 3px vertical stone edge showing heavy slab weight
            if u < 0.34:
                idx = 3
            elif u < 0.68:
                idx = 2
            else:
                idx = 1
            if (x + y) % 7 == 0:
                idx = max(1, idx - 1)
            put(img, x, y, stone[idx])

    # Cast shadow of chunky wooden knob onto top of stone lid
    for sx, sy, s_idx in [
        (22, 7, 2), (23, 7, 2), (24, 7, 3),
        (21, 8, 1), (22, 8, 1), (23, 8, 2), (24, 8, 3),
        (20, 9, 2), (21, 9, 2), (22, 9, 3),
    ]:
        if (sx, sy) in lid_top_mask and not is_border_4(lid_full_mask, sx, sy):
            put(img, sx, sy, stone[s_idx])

    # 5. Chunky wooden knob atop center of shifted stone lid (x=16..25, y=2..8)
    knob_rows = {
        2: list(range(18, 24)),
        3: list(range(16, 26)),
        4: list(range(16, 26)),
        5: list(range(16, 26)),
        6: list(range(17, 25)),
        7: list(range(18, 24)),
        8: list(range(19, 23)),
    }
    knob_mask = {(x, y) for y, xs in knob_rows.items() for x in xs}
    for (x, y) in knob_mask:
        if is_border_4(knob_mask, x, y):
            put(img, x, y, wood[0])
        elif y <= 4:
            # 3/4 visible top wooden plane of chunky knob
            if x <= 19:
                put(img, x, y, wood[6])
            elif x <= 22:
                put(img, x, y, wood[5] if (x + y) % 3 != 0 else wood[4])
            else:
                put(img, x, y, wood[4])
        elif y <= 6:
            # Turned front face of knob cap
            if x <= 18:
                put(img, x, y, wood[4])
            elif x <= 21:
                put(img, x, y, wood[3])
            elif x <= 23:
                put(img, x, y, wood[2])
            else:
                put(img, x, y, wood[1])
        else:
            # Sturdy short neck
            put(img, x, y, wood[3] if x <= 20 else wood[1])

    return img


def build_salt_crust_loaf():
    random.seed(303)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = P["cedar"]
    darkwood = P["darkwood"]
    white = P["white"]
    ink = P["ink"]
    asphalt = P["asphalt"]

    # 1. Ground contact shadows under the two board feet and raised center span (y=13 kept open air gap)
    for x in range(5, 10):
        put(img, x, 15, ink[0] if 6 <= x <= 8 else asphalt[0])
    put(img, 4, 14, asphalt[1])
    put(img, 9, 14, asphalt[1])

    for x in range(22, 27):
        put(img, x, 15, ink[0] if 23 <= x <= 25 else asphalt[0])
    put(img, 22, 14, asphalt[1])
    put(img, 27, 14, asphalt[1])

    for x in range(10, 22):
        put(img, x, 14, asphalt[0] if 12 <= x <= 19 else asphalt[1])

    # 2. Footed wooden breadboard (x=1..30, y=7..14) in warm cedar ramp
    board_rows = {
        7: list(range(4, 29)),
        8: list(range(2, 30)),
        9: list(range(1, 31)),
        10: list(range(1, 31)),
        11: list(range(1, 31)),
        12: list(range(2, 30)),
        13: list(range(5, 9)) + list(range(23, 27)),
        14: list(range(5, 9)) + list(range(23, 27)),
    }
    board_mask = {(x, y) for y, xs in board_rows.items() for x in xs}

    for (x, y) in board_mask:
        if is_border_4(board_mask, x, y):
            put(img, x, y, cedar[0])
        elif y <= 10:
            # 3/4 top surface of breadboard (visible on left lug, front strip, and right deck)
            if x <= 6:
                col = cedar[6] if (y == 9 and x <= 4) else cedar[5]
            elif x <= 24:
                col = cedar[5] if (x % 5 != 0) else cedar[4]
            else:
                # Loaf shadow cast onto right end of board
                if x <= 27 and y <= 9:
                    col = cedar[2]
                else:
                    col = cedar[4] if x <= 27 else cedar[3]
            put(img, x, y, col)
        elif y == 11:
            # Front plank thickness
            if x <= 11:
                col = cedar[3]
            elif x <= 22:
                col = cedar[2]
            else:
                col = cedar[1]
            put(img, x, y, col)
        elif y == 12:
            # Top of integral feet tucked beneath plank bevel
            put(img, x, y, cedar[2] if x in (6, 24) else cedar[1])
        elif y == 13:
            # Lit left and shaded right face of the two sturdy feet
            if x in (6, 24):
                put(img, x, y, cedar[3])
            else:
                put(img, x, y, cedar[2] if x == 7 else cedar[1])

    # 3. Long dark loaf resting on the breadboard (x=4..26, y=2..9)
    loaf_rows = {
        2: list(range(6, 25)),
        3: list(range(5, 26)),
        4: list(range(5, 26)),
        5: list(range(4, 27)),
        6: list(range(4, 27)),
        7: list(range(4, 27)),
        8: list(range(4, 27)),
        9: list(range(6, 25)),
    }
    loaf_mask = {(x, y) for y, xs in loaf_rows.items() for x in xs}
    for (x, y) in loaf_mask:
        if is_border_4(loaf_mask, x, y):
            put(img, x, y, darkwood[0])
        else:
            if y <= 5:
                col = darkwood[5] if x <= 15 else darkwood[4]
            elif y == 6:
                if x <= 10:
                    col = darkwood[5] if x % 2 == 0 else darkwood[4]
                elif x <= 19:
                    col = darkwood[4] if x % 3 != 0 else darkwood[5]
                else:
                    col = darkwood[3]
            elif y == 7:
                if x <= 9:
                    col = darkwood[4] if x == 7 else darkwood[3]
                elif x <= 19:
                    col = darkwood[3] if x % 4 != 0 else darkwood[2]
                else:
                    col = darkwood[2]
            else:
                col = darkwood[2] if x <= 10 else darkwood[1]
            put(img, x, y, col)

    # Extra contact shadow on breadboard deck directly right/front of loaf heel
    put(img, 25, 9, cedar[1])
    put(img, 26, 9, cedar[2])
    put(img, 27, 9, cedar[2])

    # 4. Thick white salt crust cracked into three distinct raised plates along top (y=1..5)
    # Plate 1: x=5..10 | Fissure 1: x=11 | Plate 2: x=12..18 | Fissure 2: x=19 | Plate 3: x=20..25

    # Plate 1 (Left raised salt plate)
    hspan(img, 1, 6, 10, white[0])
    for y in (2, 3, 4):
        put(img, 5, y, white[0])
    plate1_pixels = {
        (6, 2): white[6], (7, 2): white[6], (8, 2): white[5], (9, 2): white[5], (10, 2): white[4],
        (6, 3): white[5], (7, 3): white[6], (8, 3): white[4], (9, 3): white[5], (10, 3): white[2],
        (6, 4): white[3], (7, 4): white[3], (8, 4): white[2], (9, 4): white[2], (10, 4): white[1],
    }
    for (px, py), col in plate1_pixels.items():
        put(img, px, py, col)
    hspan(img, 5, 6, 9, white[0])

    # Fissure 1 (jagged crack exposing warm baked dark crust between Plate 1 & Plate 2)
    put(img, 11, 1, (0, 0, 0, 0))
    put(img, 11, 2, darkwood[0])
    put(img, 11, 3, darkwood[5])
    put(img, 11, 4, darkwood[4])
    put(img, 10, 5, darkwood[3])
    put(img, 11, 5, darkwood[5])

    # Plate 2 (Center raised salt plate)
    hspan(img, 1, 12, 18, white[0])
    plate2_pixels = {
        (12, 2): white[6], (13, 2): white[6], (14, 2): white[5], (15, 2): white[6], (16, 2): white[5], (17, 2): white[4], (18, 2): white[3],
        (12, 3): white[5], (13, 3): white[5], (14, 3): white[6], (15, 3): white[4], (16, 3): white[5], (17, 3): white[4], (18, 3): white[2],
        (12, 4): white[3], (13, 4): white[3], (14, 4): white[2], (15, 4): white[3], (16, 4): white[2], (17, 4): white[2], (18, 4): white[1],
    }
    for (px, py), col in plate2_pixels.items():
        put(img, px, py, col)
    hspan(img, 5, 12, 18, white[0])

    # Fissure 2 (jagged crack between Plate 2 & Plate 3)
    put(img, 19, 1, (0, 0, 0, 0))
    put(img, 19, 2, darkwood[0])
    put(img, 19, 3, darkwood[4])
    put(img, 19, 4, darkwood[5])
    put(img, 19, 5, darkwood[3])

    # Plate 3 (Right raised salt plate)
    hspan(img, 1, 20, 24, white[0])
    for y in (2, 3, 4):
        put(img, 25, y, white[0])
    plate3_pixels = {
        (20, 2): white[6], (21, 2): white[5], (22, 2): white[6], (23, 2): white[4], (24, 2): white[4],
        (20, 3): white[5], (21, 3): white[4], (22, 3): white[5], (23, 3): white[4], (24, 3): white[3],
        (20, 4): white[3], (21, 4): white[2], (22, 4): white[2], (23, 4): white[1], (24, 4): white[1],
    }
    for (px, py), col in plate3_pixels.items():
        put(img, px, py, col)
    hspan(img, 5, 20, 24, white[0])

    # Coarse salt crystal flecks on loaf front and breadboard surface
    put(img, 8, 7, white[4])
    put(img, 19, 6, white[5])
    put(img, 3, 9, white[6])
    put(img, 28, 9, white[4])

    return img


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
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pewter-tankard-planter", (32, 32), build_pewter_tankard_planter()),
        ("fa-lidded-mustard-crock", (32, 32), build_lidded_mustard_crock()),
        ("fa-salt-crust-loaf", (32, 16), build_salt_crust_loaf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()