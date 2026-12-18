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


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(px, x, y, color)


def spans_to_mask(spans_dict):
    mask = set()
    for y, segs in spans_dict.items():
        if isinstance(segs[0], int):
            segs = [segs]
        for xl, xr in segs:
            for x in range(xl, xr + 1):
                if 0 <= x < 32 and 0 <= y < 32:
                    mask.add((x, y))
    return mask


def is_border(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_purple_cabbage_dye_pot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Soft opaque contact shadow under the pot base
    hline(px, 10, 22, 27, c("pavement", 0))
    hline(px, 8, 24, 28, c("pavement", 1))
    hline(px, 10, 22, 28, c("pavement", 0))
    hline(px, 9, 23, 29, c("pavement", 1))
    hline(px, 11, 21, 29, c("pavement", 0))
    hline(px, 12, 20, 30, c("pavement", 1))

    # White pottery pot silhouette (3/4 top-down rolled rim + plump belly)
    pot_spans = {
        5: (11, 20),
        6: (8, 23),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (6, 25),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (9, 22),
        26: (10, 21),
        27: (12, 19),
        28: (14, 17),
    }
    pot_mask = spans_to_mask(pot_spans)

    # Shade the pottery body with top-left lighting
    for x, y in pot_mask:
        if is_border(pot_mask, x, y):
            put(px, x, y, c("white", 0))
            continue

        dist_light = math.hypot((x - 10.5) / 1.0, (y - 16.5) / 1.05)
        if dist_light < 3.4:
            shade = 6
        elif dist_light < 6.4:
            shade = 5
        elif dist_light < 9.5:
            shade = 4
        elif dist_light < 12.2:
            shade = 3
        elif dist_light < 14.5:
            shade = 2
        else:
            shade = 1

        # Subtle reflected light inside right contour
        xl, xr = pot_spans[y]
        if x == xr - 1 and 15 <= y <= 21:
            shade = max(shade, 2)

        # Horizontal ceramic wheel groove across lower-middle belly
        groove_y = 20 if 11 <= x <= 20 else 19
        if y == groove_y and xl + 1 < x < xr - 1:
            shade = max(1, shade - 1)
        elif y == groove_y + 1 and 8 <= x <= 17:
            shade = min(6, shade + 1)

        put(px, x, y, c("white", shade))

    # 3/4 top-down rolled ceramic rim and under-lip neck shadow
    for x in range(5, 27):
        dx = (x - 15.5) / 10.8
        if abs(dx) <= 1.0:
            rim_front_y = int(round(9.7 + 4.3 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            rim_back_y = int(round(9.4 - 4.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))

            # Back rim top surface
            if (x, rim_back_y + 1) in pot_mask and not is_border(pot_mask, x, rim_back_y + 1):
                put(px, x, rim_back_y + 1, c("white", 6 if x < 16 else 4))

            # Front rolled rim highlight and under-lip shadow
            lip_hi = 6 if x < 13 else (5 if x < 18 else (4 if x < 22 else 3))
            if (x, rim_front_y - 1) in pot_mask and not is_border(pot_mask, x, rim_front_y - 1):
                put(px, x, rim_front_y - 1, c("white", lip_hi))
            if (x, rim_front_y) in pot_mask and not is_border(pot_mask, x, rim_front_y):
                put(px, x, rim_front_y, c("white", max(2, lip_hi - 2)))
            if (x, rim_front_y + 1) in pot_mask and not is_border(pot_mask, x, rim_front_y + 1):
                put(px, x, rim_front_y + 1, c("white", 1 if x >= 15 else 2))

    # Inner ceramic wall & exposed violet dye liquid in open top
    inner_wall = {
        7: (10, 21),
        8: (8, 23),
        9: (7, 24),
        10: (7, 24),
        11: (8, 23),
        12: (10, 21),
    }
    for y, (xl, xr) in inner_wall.items():
        for x in range(xl, xr + 1):
            if y == 7:
                put(px, x, y, c("white", 2 if x < 15 else 3))
            else:
                put(px, x, y, c("white", 1 if x < 15 else 2))

    liquid_spans = {
        8: (10, 21),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (11, 20),
    }
    liquid_mask = spans_to_mask(liquid_spans)
    for x, y in liquid_mask:
        if is_border(liquid_mask, x, y):
            put(px, x, y, c("ink", 1))
        else:
            d = math.hypot((x - 16.0) / 1.6, (y - 10.2) / 0.8)
            if d < 1.8:
                put(px, x, y, c("navy", 4))
            elif (x + y) % 3 == 0:
                put(px, x, y, c("pink", 1))
            elif x < 13:
                put(px, x, y, c("ink", 2))
            else:
                put(px, x, y, c("navy", 3))

    # Violet liquid surface swirls & glossy ripple highlights
    hline(px, 13, 17, 9, c("navy", 5))
    put(px, 14, 9, c("pink", 4))
    hline(px, 12, 15, 10, c("pink", 2))
    hline(px, 16, 19, 10, c("navy", 4))
    hline(px, 14, 18, 11, c("navy", 5))
    put(px, 12, 11, c("pink", 1))

    # Cast shadows from curling cabbage leaves onto the white pot sides
    for y in range(12, 20):
        if (6, y) in pot_mask and not is_border(pot_mask, 6, y):
            put(px, 6, y, c("white", 1))
        if (7, y) in pot_mask and y <= 17:
            put(px, 7, y, c("white", 2))
        if (8, y) in pot_mask and y <= 15:
            put(px, 8, y, c("white", 2))

    for y in range(12, 20):
        if (24, y) in pot_mask and not is_border(pot_mask, 24, y):
            put(px, 24, y, c("white", 0))
        if (23, y) in pot_mask and y <= 18:
            put(px, 23, y, c("white", 1))
        if (22, y) in pot_mask and y <= 15:
            put(px, 22, y, c("white", 1))

    # Left broad purple cabbage leaf curling out over left side
    left_leaf_spans = {
        4: (5, 8),
        5: (4, 9),
        6: (3, 10),
        7: (2, 10),
        8: (2, 10),
        9: (1, 10),
        10: (1, 9),
        11: (1, 9),
        12: (2, 8),
        13: (1, 8),
        14: (1, 8),
        15: (1, 7),
        16: (2, 7),
        17: (1, 6),
        18: (1, 6),
        19: (2, 5),
        20: (3, 4),
    }
    left_mask = spans_to_mask(left_leaf_spans)
    for x, y in left_mask:
        if is_border(left_mask, x, y):
            # Submerged base edge meets violet dye darkly
            if x >= 8 and 8 <= y <= 10:
                put(px, x, y, c("ink", 1))
            else:
                put(px, x, y, c("pink", 0))
        else:
            if y <= 7 and x <= 7:
                put(px, x, y, c("pink", 3))
            elif x <= 3 and y >= 16:
                # Upturned curling tip highlight
                put(px, x, y, c("pink", 3))
            elif x >= 7 or y >= 15:
                put(px, x, y, c("pink", 1))
            else:
                put(px, x, y, c("pink", 2))

    # Left cabbage leaf midrib and branching veins
    left_midrib = [(9, 9), (8, 8), (7, 7), (6, 6), (5, 7), (5, 8), (5, 9), (5, 10), (4, 11), (4, 12), (4, 13), (4, 14), (3, 15), (3, 16), (3, 17)]
    for idx, (vx, vy) in enumerate(left_midrib):
        put(px, vx, vy, c("pink", 5 if 2 <= idx <= 8 else 4))
    for vx, vy in [(4, 6), (3, 8), (2, 10), (7, 10), (6, 12), (2, 14), (5, 15), (2, 18), (3, 19)]:
        if (vx, vy) in left_mask and not is_border(left_mask, vx, vy):
            put(px, vx, vy, c("pink", 4))

    # Right broad purple cabbage leaf curling out over right side
    right_leaf_spans = {
        4: (23, 26),
        5: (22, 27),
        6: (21, 28),
        7: (21, 29),
        8: (21, 29),
        9: (21, 30),
        10: (22, 30),
        11: (22, 30),
        12: (23, 29),
        13: (23, 30),
        14: (23, 30),
        15: (24, 30),
        16: (24, 29),
        17: (25, 30),
        18: (25, 30),
        19: (26, 30),
        20: (26, 29),
        21: (27, 28),
    }
    right_mask = spans_to_mask(right_leaf_spans)
    for x, y in right_mask:
        if is_border(right_mask, x, y):
            if x <= 23 and 8 <= y <= 10:
                put(px, x, y, c("ink", 1))
            else:
                put(px, x, y, c("pink", 0))
        else:
            if y <= 7 and x <= 26:
                put(px, x, y, c("pink", 3))
            elif y >= 18 and x >= 27:
                # Upturned curling tip edge
                put(px, x, y, c("pink", 3))
            elif x >= 28 or y >= 14:
                put(px, x, y, c("rooftile", 1))
            elif x <= 24:
                put(px, x, y, c("pink", 2))
            else:
                put(px, x, y, c("pink", 1))

    # Right cabbage leaf midrib and branching veins
    right_midrib = [(22, 9), (23, 8), (24, 7), (25, 6), (26, 7), (26, 8), (26, 9), (26, 10), (27, 11), (27, 12), (27, 13), (27, 14), (27, 15), (28, 16), (28, 17), (28, 18)]
    for idx, (vx, vy) in enumerate(right_midrib):
        put(px, vx, vy, c("pink", 5 if 2 <= idx <= 6 else 4))
    for vx, vy in [(27, 6), (28, 8), (24, 10), (29, 11), (25, 13), (29, 14), (28, 19)]:
        if (vx, vy) in right_mask and not is_border(right_mask, vx, vy):
            put(px, vx, vy, c("pink", 3 if vx >= 28 else 4))

    # Single glossy purple drip spilling over front lip down the white belly
    put(px, 15, 12, c("pink", 2))
    put(px, 16, 12, c("pink", 1))
    put(px, 15, 13, c("pink", 3))
    put(px, 16, 13, c("pink", 1))
    put(px, 15, 14, c("pink", 2))
    put(px, 16, 14, c("pink", 0))
    for y in range(15, 19):
        put(px, 15, y, c("pink", 2 if y % 2 == 1 else 1))
        put(px, 16, y, c("ink", 1))
    # Plump hanging teardrop bead at end of drip
    put(px, 14, 19, c("pink", 0))
    put(px, 15, 19, c("pink", 2))
    put(px, 16, 19, c("pink", 1))
    put(px, 17, 19, c("ink", 1))

    put(px, 14, 20, c("pink", 0))
    put(px, 15, 20, c("pink", 4))  # Specular wet glint
    put(px, 16, 20, c("navy", 3))
    put(px, 17, 20, c("ink", 1))

    put(px, 14, 21, c("pink", 0))
    put(px, 15, 21, c("pink", 1))
    put(px, 16, 21, c("ink", 2))
    put(px, 17, 21, c("ink", 1))

    put(px, 15, 22, c("ink", 1))
    put(px, 16, 22, c("ink", 1))
    put(px, 16, 23, c("white", 2))  # Subtle contact shadow under hanging bead

    return img


def draw_split_citrus_flask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Soft opaque contact shadow under the flat glass base
    hline(px, 5, 27, 28, c("pavement", 1))
    hline(px, 5, 27, 29, c("pavement", 1))
    hline(px, 7, 25, 29, c("pavement", 0))
    hline(px, 8, 25, 30, c("pavement", 1))

    # Two orange glass bulbs sharing a flat base and divided by a deep front cleft
    orange_spans = {
        11: [(7, 11), (12, 19), (20, 24)],
        12: (6, 25),
        13: (5, 26),
        14: (4, 27),
        15: [(4, 14), (17, 27)],
        16: [(3, 14), (17, 28)],
        17: [(3, 14), (17, 28)],
        18: [(3, 14), (17, 28)],
        19: [(3, 14), (17, 28)],
        20: [(3, 14), (17, 28)],
        21: [(3, 14), (17, 28)],
        22: [(3, 14), (17, 28)],
        23: [(4, 14), (17, 27)],
        24: [(4, 14), (17, 27)],
        25: (4, 27),
        26: (4, 27),
        27: (5, 26),
        28: (6, 25),
    }
    orange_mask = spans_to_mask(orange_spans)

    for x, y in orange_mask:
        if is_border(orange_mask, x, y):
            put(px, x, y, c("orange", 0))
            continue

        # Shared thick flat glass base slab (y = 26..27)
        if y == 27:
            if x < 12:
                put(px, x, y, c("orange", 5 if x < 9 else 4))
            elif x < 19:
                put(px, x, y, c("orange", 3))
            else:
                put(px, x, y, c("orange", 2 if x < 23 else 1))
            continue

        if y == 26:
            if x in (15, 16):
                put(px, x, y, c("orange", 1))
            elif x < 13:
                put(px, x, y, c("orange", 4 if x < 9 else 3))
            elif x < 20:
                put(px, x, y, c("orange", 2))
            else:
                put(px, x, y, c("orange", 1))
            continue

        # Deep recessed central V-cleft groove above and below the open split
        if x in (15, 16) and (y <= 15 or y == 25):
            put(px, x, y, c("orange", 0 if y in (14, 15, 25) else 1))
            continue

        # Left bulb vs Right bulb 3D blown-glass shading (3/4 top-down domes)
        if x <= 14:
            d_top = math.hypot((x - 7.5) / 1.0, (y - 15.2) / 0.95)
            if d_top < 2.3:
                shade = 5
            elif d_top < 4.5 or y <= 14:
                shade = 4
            elif d_top < 7.2:
                shade = 3
            elif x >= 12 or y >= 24:
                shade = 1
            else:
                shade = 2

            # Translucent lower glass caustic glow inside left bulb
            if 7 <= x <= 11 and 22 <= y <= 23:
                shade = 4
            elif x == 13 and 17 <= y <= 23:
                shade = 1
        else:
            d_top = math.hypot((x - 20.5) / 1.0, (y - 15.5) / 0.95)
            if d_top < 1.9:
                shade = 5
            elif d_top < 4.0 or (y <= 14 and x <= 23):
                shade = 4
            elif d_top < 6.8 and x <= 24:
                shade = 3
            elif x >= 25 or y >= 24:
                shade = 1
            else:
                shade = 2

            # Translucent lower caustic & right glass wall rim reflection
            if 20 <= x <= 23 and 22 <= y <= 23:
                shade = 3
            if x == 26 and 17 <= y <= 22:
                shade = 3
            if x == 18 and 17 <= y <= 23:
                shade = max(shade, 2)

        put(px, x, y, c("orange", shade))

    # Crisp glass specular highlights on both 3/4 upper bulb domes
    for sx, sy in [(6, 14), (7, 14), (6, 15), (5, 16), (6, 18), (19, 14), (20, 14), (19, 15), (19, 17)]:
        put(px, sx, sy, c("orange", 5))

    # Stubby green glass neck joining the two orange bulbs
    neck_spans = {
        5: (13, 18),
        6: (11, 20),
        7: (11, 20),
        8: (11, 20),
        9: (12, 19),
        10: (12, 19),
        11: (12, 19),
        12: (12, 19),
        13: (14, 17),
    }
    neck_mask = spans_to_mask(neck_spans)
    for x, y in neck_mask:
        if is_border(neck_mask, x, y):
            put(px, x, y, c("green", 0))
        else:
            if x <= 14:
                put(px, x, y, c("green", 5 if x == 13 else 4))
            elif x <= 16:
                put(px, x, y, c("green", 3))
            elif x == 17:
                put(px, x, y, c("green", 2))
            else:
                put(px, x, y, c("green", 1))

    # Cork stopper seated inside the top mouth of the green neck (3/4 top plane visible)
    cork_spans = {
        2: (14, 17),
        3: (13, 18),
        4: (13, 18),
        5: (13, 18),
        6: (13, 18),
        7: (14, 17),
    }
    cork_mask = spans_to_mask(cork_spans)
    for x, y in cork_mask:
        if is_border(cork_mask, x, y) and y < 7:
            put(px, x, y, c("cedar", 0))
        elif y == 3:
            # Visible flat 3/4 top ellipse of the cork
            put(px, x, y, c("cedar", 6 if x <= 15 else 5))
        elif y == 4:
            put(px, x, y, c("cedar", 5 if x <= 16 else 4))
        else:
            if x == 13 or x == 18:
                put(px, x, y, c("cedar", 0))
            elif x == 14:
                put(px, x, y, c("cedar", 5 if y == 5 else 4))
            elif x == 15:
                put(px, x, y, c("cedar", 4 if y == 5 else 3))
            elif x == 16:
                put(px, x, y, c("cedar", 2 if y == 5 else 3))
            else:
                put(px, x, y, c("cedar", 1 if y == 7 else 2))

    # Redraw front arc of the thick green glass lip wrapping in front of the cork base
    put(px, 12, 7, c("green", 4))
    put(px, 13, 7, c("green", 0))
    hline(px, 14, 17, 7, c("green", 0))
    put(px, 18, 7, c("green", 0))
    put(px, 19, 7, c("green", 2))

    put(px, 11, 8, c("green", 0))
    put(px, 12, 8, c("green", 5))
    put(px, 13, 8, c("green", 5))
    put(px, 14, 8, c("green", 4))
    put(px, 15, 8, c("green", 4))
    put(px, 16, 8, c("green", 3))
    put(px, 17, 8, c("green", 3))
    put(px, 18, 8, c("green", 2))
    put(px, 19, 8, c("green", 1))
    put(px, 20, 8, c("green", 0))

    # Under-lip glass shadow on stubby green neck
    hline(px, 13, 15, 9, c("green", 2))
    hline(px, 16, 18, 9, c("green", 1))
    put(px, 13, 10, c("green", 5))
    put(px, 13, 11, c("green", 4))

    return img


def draw_horsetail_bottle_brush_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Soft opaque contact shadow under the blue tub
    hline(px, 7, 25, 28, c("pavement", 0))
    hline(px, 6, 26, 29, c("pavement", 1))
    hline(px, 8, 24, 29, c("pavement", 0))
    hline(px, 10, 23, 30, c("pavement", 1))

    # 1. Back rim and open interior of the blue tub (3/4 top-down ellipse)
    tub_back_spans = {
        15: (9, 22),
        16: (6, 25),
        17: (4, 27),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (4, 27),
    }
    tub_back_mask = spans_to_mask(tub_back_spans)
    for x, y in tub_back_mask:
        if y == 15 or x in (3, 28) or (y == 16 and x in (6, 7, 8, 23, 24, 25)) or (y == 17 and x in (4, 5, 26, 27)):
            put(px, x, y, c("blue", 0))
        elif y == 16:
            put(px, x, y, c("blue", 5 if x < 16 else 4))
        elif y == 17 and x in (6, 7, 24, 25):
            put(px, x, y, c("blue", 4 if x < 15 else 3))
        else:
            # Open interior wall of the blue tub (lit on center-right so dark wooden handles pop)
            if y == 17:
                put(px, x, y, c("blue", 2 if x < 11 else 3))
            else:
                if x < 7:
                    put(px, x, y, c("blue", 2))
                elif x < 15:
                    put(px, x, y, c("blue", 3))
                elif x < 24:
                    put(px, x, y, c("blue", 4))
                else:
                    put(px, x, y, c("blue", 3))

    # 2. Dark wooden handles visible below the bristles and above the front rim
    def draw_handle(row_spans):
        for y, (xl, xr) in row_spans.items():
            put(px, xl, y, c("darkwood", 0))
            put(px, xl + 1, y, c("darkwood", 5 if y <= 17 else 4))
            put(px, xl + 2, y, c("darkwood", 3 if y <= 17 else 2))
            put(px, xr, y, c("darkwood", 0))

    left_handle = {
        12: (7, 10),
        13: (7, 10),
        14: (8, 11),
        15: (8, 11),
        16: (8, 11),
        17: (8, 11),
        18: (9, 12),
        19: (9, 12),
        20: (9, 12),
        21: (9, 12),
    }
    center_handle = {y: (14, 17) for y in range(11, 22)}
    right_handle = {
        12: (21, 24),
        13: (21, 24),
        14: (20, 23),
        15: (20, 23),
        16: (20, 23),
        17: (20, 23),
        18: (19, 22),
        19: (19, 22),
        20: (19, 22),
        21: (19, 22),
    }
    draw_handle(left_handle)
    draw_handle(center_handle)
    draw_handle(right_handle)

    # Turned wooden collar rings just under each bristle head
    put(px, 15, 12, c("darkwood", 3))
    put(px, 16, 12, c("darkwood", 2))
    put(px, 9, 14, c("darkwood", 3))
    put(px, 10, 14, c("darkwood", 2))
    put(px, 21, 14, c("darkwood", 3))
    put(px, 22, 14, c("darkwood", 2))

    # 3. Three broad cream horsetail bottle brushes rising at different angles
    def draw_brush_head(brush_spans, top_crown_pt):
        b_mask = spans_to_mask(brush_spans)
        min_y = min(brush_spans.keys())
        for y, (xl, xr) in brush_spans.items():
            width = max(1, xr - xl)
            for x in range(xl, xr + 1):
                if is_border(b_mask, x, y):
                    put(px, x, y, c("cream", 0))
                    continue
                u = (x - xl) / float(width)
                ry = y - min_y
                if ry <= 2:
                    put(px, x, y, c("cream", 6 if u < 0.6 else 5))
                else:
                    # 3/4 forward-curving radial bristle whorls
                    whorl = (ry + (1 if 0.25 < u < 0.75 else 0)) % 2
                    if u < 0.30:
                        shade = 6 if whorl == 0 else 5
                    elif u < 0.58:
                        shade = 5 if whorl == 0 else 4
                    elif u < 0.80:
                        shade = 3 if whorl == 0 else 2
                    else:
                        shade = 2 if whorl == 0 else 1
                    put(px, x, y, c("cream", shade))
        # 3/4 top radial bristle core pip
        put(px, top_crown_pt[0], top_crown_pt[1], c("cream", 3))

    left_brush = {
        3: (3, 6),
        4: (2, 8),
        5: (1, 8),
        6: (2, 9),
        7: (2, 10),
        8: (3, 10),
        9: (3, 11),
        10: (4, 11),
        11: (4, 11),
        12: (5, 11),
        13: (6, 10),
    }
    center_brush = {
        1: (14, 17),
        2: (13, 18),
        3: (12, 19),
        4: (13, 18),
        5: (12, 19),
        6: (12, 19),
        7: (13, 18),
        8: (12, 19),
        9: (12, 19),
        10: (13, 18),
        11: (13, 18),
    }
    right_brush = {
        3: (25, 28),
        4: (23, 29),
        5: (23, 30),
        6: (22, 29),
        7: (21, 29),
        8: (21, 28),
        9: (20, 28),
        10: (20, 27),
        11: (20, 27),
        12: (20, 26),
        13: (21, 25),
    }

    draw_brush_head(left_brush, (4, 4))
    draw_brush_head(center_brush, (15, 2))
    draw_brush_head(right_brush, (26, 4))

    # 4. Front rim and cylindrical front wall of the blue tub (overlapping handle bases)
    def front_rim_top(x):
        if x in (3, 28):
            return 18
        if x in (4, 5, 26, 27):
            return 19
        if 6 <= x <= 9 or 22 <= x <= 25:
            return 20
        return 21

    tub_front_spans = {
        18: [(3, 3), (28, 28)],
        19: [(2, 5), (26, 29)],
        20: [(2, 9), (22, 29)],
        21: (2, 29),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }

    for y, segs in tub_front_spans.items():
        if isinstance(segs[0], int):
            segs = [segs]
        for xl, xr in segs:
            for x in range(xl, xr + 1):
                # Side lug handles at x = 2..3 and x = 28..29 (y = 19..21)
                if x in (2, 29):
                    put(px, x, y, c("blue", 0))
                    continue
                if x == 3 and 19 <= y <= 21:
                    put(px, x, y, c("blue", 0 if y == 21 else 4))
                    continue
                if x == 28 and 19 <= y <= 21:
                    put(px, x, y, c("blue", 0 if y == 21 else 2))
                    continue

                # Outer left, right, and bottom contour of the blue tub
                if y == 28 or x == xl or x == xr or (y == 27 and x in (7, 8, 23, 24)):
                    put(px, x, y, c("blue", 0))
                    continue

                rt = front_rim_top(x)
                if y == rt:
                    # Crisp dark inner lip of front rim cutting in front of wooden handles
                    put(px, x, y, c("blue", 1 if x < 14 else 0))
                elif y == rt + 1:
                    # Bright rolled top face of front rim
                    put(px, x, y, c("blue", 5 if x < 18 else (4 if x < 24 else 3)))
                elif y == rt + 2:
                    # Under-rim shadow
                    put(px, x, y, c("blue", 2 if x < 17 else 1))
                else:
                    # Cylindrical front body shading + horizontal molded tub hoop
                    if x < 7:
                        shade = 3
                    elif x < 11:
                        shade = 5 if x in (7, 8) and y <= 25 else 4
                    elif x < 17:
                        shade = 3
                    elif x < 22:
                        shade = 2
                    else:
                        shade = 2 if x == xr - 1 else 1

                    hoop_y = 25 if 10 <= x <= 21 else 24
                    if y == hoop_y:
                        shade = max(1, shade - 1)
                    elif y == hoop_y + 1 and x < 20:
                        shade = min(5, shade + 1)

                    put(px, x, y, c("blue", shade))

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")

    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-purple-cabbage-dye-pot": draw_purple_cabbage_dye_pot(),
        "fa-split-citrus-flask": draw_split_citrus_flask(),
        "fa-horsetail-bottle-brush-tub": draw_horsetail_bottle_brush_tub(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()