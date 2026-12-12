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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, x: int, y: int, color: tuple[int, int, int, int], w: int = 32, h: int = 48) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_contact_shadow(px) -> None:
    asphalt = PAL["asphalt"]
    for y in range(40, 47):
        for x in range(2, 30):
            d_roots = ((x - 15.5) / 13.0) ** 2 + ((y - 42.2) / 2.1) ** 2
            d_stool = ((x - 15.5) / 9.8) ** 2 + ((y - 44.3) / 2.2) ** 2
            if d_roots <= 1.0 or d_stool <= 1.0:
                put(px, x, y, asphalt[1])
            d_roots_in = ((x - 15.5) / 11.2) ** 2 + ((y - 42.2) / 1.4) ** 2
            d_stool_in = ((x - 15.5) / 7.8) ** 2 + ((y - 44.3) / 1.5) ** 2
            if d_roots_in <= 1.0 or d_stool_in <= 1.0:
                put(px, x, y, asphalt[0])


def draw_lower_stem_and_roots(px) -> None:
    fol = PAL["foliage"]
    mask: set[tuple[int, int]] = set()

    # Central lower stem behind the stool
    for y in range(36, 42):
        for x in range(13, 19):
            mask.add((x, y))

    # Left root foot sweeping outward behind the left stool leg
    left_rows = {
        38: (11, 14),
        39: (6, 14),
        40: (4, 14),
        41: (3, 14),
        42: (3, 13),
        43: (4, 8),
    }
    for y, (x0, x1) in left_rows.items():
        for x in range(x0, x1 + 1):
            mask.add((x, y))

    # Right root foot sweeping outward behind the right stool leg
    right_rows = {
        38: (17, 20),
        39: (17, 25),
        40: (17, 27),
        41: (17, 28),
        42: (18, 28),
        43: (23, 27),
    }
    for y, (x0, x1) in right_rows.items():
        for x in range(x0, x1 + 1):
            mask.add((x, y))

    # Fill interior shading (top-left light source + under-stool shadow)
    for (x, y) in mask:
        if x <= 14 and y >= 39 and x < 13:
            # Left root foot interior
            if y == 39:
                col = fol[4]
            elif y == 40:
                col = fol[5] if 5 <= x <= 8 else fol[4]
            elif y == 41:
                col = fol[4] if x <= 7 else fol[3]
            else:
                col = fol[2] if x <= 7 else fol[1]
        elif x >= 17 and y >= 39 and x > 18:
            # Right root foot interior (shaded side)
            if y == 39:
                col = fol[3]
            elif y == 40:
                col = fol[4] if 22 <= x <= 24 else fol[3]
            elif y == 41:
                col = fol[3] if x <= 23 else fol[2]
            else:
                col = fol[1]
        else:
            # Central trunk behind stool
            if y <= 38:
                col = fol[1]
            else:
                if x == 14:
                    col = fol[4]
                elif x == 15:
                    col = fol[3]
                elif x == 16:
                    col = fol[2]
                else:
                    col = fol[1]
        put(px, x, y, col)

    # Outline with darkest shade of foliage ramp
    for (x, y) in mask:
        if y == 36:
            continue
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            put(px, x, y, fol[0])


def draw_upper_stem(px) -> None:
    fol = PAL["foliage"]
    # Gentle botanical arch rising behind stool up into poppy underside
    stem_rows = {
        20: (13, [0, 1, 1, 1, 1, 0]),
        21: (13, [0, 1, 2, 1, 1, 0]),
        22: (14, [0, 2, 2, 1, 1, 0]),
        23: (14, [0, 4, 3, 2, 1, 0]),
        24: (14, [0, 5, 4, 3, 2, 0]),
        25: (14, [0, 5, 4, 3, 2, 0]),
        26: (14, [0, 5, 4, 3, 1, 0]),
        27: (13, [0, 5, 4, 3, 2, 0]),
        28: (13, [0, 4, 4, 3, 1, 0]),
        29: (13, [0, 3, 3, 2, 1, 0]),
    }
    for y, (x_start, shades) in stem_rows.items():
        for dx, s in enumerate(shades):
            put(px, x_start + dx, y, fol[s])


def draw_wooden_stool(px) -> None:
    w = PAL["wood"]

    # Splayed wooden front legs (drawn before seat slab for clean overhang)
    left_leg = {
        37: (8, [0, 1, 1, 0]),
        38: (8, [0, 2, 1, 0]),
        39: (8, [0, 5, 3, 0]),
        40: (8, [0, 5, 3, 0]),
        41: (8, [0, 5, 3, 0]),
        42: (7, [0, 5, 4, 0]),
        43: (7, [0, 4, 3, 0]),
        44: (7, [0, 3, 2, 0]),
        45: (8, [0, 0]),
    }
    for y, (x0, shades) in left_leg.items():
        for dx, s in enumerate(shades):
            put(px, x0 + dx, y, w[s])

    right_leg = {
        37: (20, [0, 1, 1, 0]),
        38: (20, [0, 1, 1, 0]),
        39: (20, [0, 3, 2, 0]),
        40: (20, [0, 4, 2, 0]),
        41: (20, [0, 3, 2, 0]),
        42: (21, [0, 3, 1, 0]),
        43: (21, [0, 3, 1, 0]),
        44: (21, [0, 2, 1, 0]),
        45: (22, [0, 0]),
    }
    for y, (x0, shades) in right_leg.items():
        for dx, s in enumerate(shades):
            put(px, x0 + dx, y, w[s])

    # Round wooden stool seat in 3/4 view (7px visible top plane + 3px thick rim)
    seat_rows = {
        29: (11, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
        30: (9,  [0, 0, 5, 5, 5, 5, 4, 4, 4, 3, 3, 3, 0, 0]),
        31: (8,  [0, 6, 5, 5, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 2, 0]),
        32: (7,  [0, 6, 5, 5, 4, 4, 4, 5, 4, 4, 4, 4, 3, 3, 3, 3, 2, 0]),
        33: (7,  [0, 5, 5, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 4, 3, 3, 2, 0]),
        34: (7,  [0, 5, 6, 6, 6, 5, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 2, 0]),
        35: (7,  [0, 4, 5, 4, 6, 6, 5, 5, 5, 4, 4, 4, 4, 3, 2, 2, 1, 0]),
        36: (7,  [0, 3, 5, 5, 3, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0]),
        37: (8,  [0, 0, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 0, 0]),
        38: (10, [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    }
    for y, (x0, shades) in seat_rows.items():
        for dx, s in enumerate(shades):
            put(px, x0 + dx, y, w[s])


def draw_poppy_parasol(px) -> None:
    red = PAL["red"]
    ink = PAL["ink"]

    back_rows = {
        1: (12, 19),
        2: (9, 22),
        3: (7, 24),
        4: (6, 25),
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
    }
    left_rows = {
        4: (5, 9),
        5: (3, 11),
        6: (2, 12),
        7: (2, 13),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (1, 14),
        12: (1, 14),
        13: (1, 14),
        14: (2, 14),
        15: (2, 13),
        16: (3, 12),
        17: (4, 10),
    }
    right_rows = {
        4: (22, 26),
        5: (20, 28),
        6: (19, 29),
        7: (18, 29),
        8: (17, 30),
        9: (17, 30),
        10: (17, 30),
        11: (17, 30),
        12: (17, 30),
        13: (17, 30),
        14: (17, 29),
        15: (18, 29),
        16: (19, 28),
        17: (21, 27),
    }
    front_spans = {
        11: [(11, 20)],
        12: [(9, 22)],
        13: [(7, 24)],
        14: [(6, 25)],
        15: [(5, 26)],
        16: [(4, 27)],
        17: [(4, 27)],
        18: [(5, 26)],
        19: [(6, 25)],
        20: [(8, 23)],
        21: [(10, 14), (17, 21)],
    }

    back_set = {(x, y) for y, (x0, x1) in back_rows.items() for x in range(x0, x1 + 1)}
    left_set = {(x, y) for y, (x0, x1) in left_rows.items() for x in range(x0, x1 + 1)}
    right_set = {(x, y) for y, (x0, x1) in right_rows.items() for x in range(x0, x1 + 1)}
    front_set = {
        (x, y)
        for y, spans in front_spans.items()
        for (x0, x1) in spans
        for x in range(x0, x1 + 1)
    }
    canopy_union = back_set | left_set | right_set | front_set

    # 1. Back broad petal
    for (x, y) in back_set:
        dist_center = math.hypot((x - 15.5) * 0.85, (y - 10.0) * 1.3)
        if y == 2 and 10 <= x <= 15:
            s = 5
        elif y == 3 and 8 <= x <= 12:
            s = 5
        elif dist_center < 3.6:
            s = 1
        elif dist_center < 5.3:
            s = 2
        elif x <= 16 and y <= 5:
            s = 4
        elif x <= 19 and y <= 6:
            s = 3
        else:
            s = 3 if y <= 4 else 2
        # Subtle radial petal fold lines
        if (x == 13 and 4 <= y <= 6) or (x == 18 and 4 <= y <= 6):
            s = max(1, s - 1)
        put(px, x, y, red[s])

    # Drop-shadows on back petal along lateral petal seams
    for y, (lx0, lx1) in left_rows.items():
        if (lx1 + 1, y) in back_set and y <= 9:
            put(px, lx1 + 1, y, red[1])
    for y, (rx0, rx1) in right_rows.items():
        if (rx0 - 1, y) in back_set and y <= 9:
            put(px, rx0 - 1, y, red[1])

    # 2. Left broad petal (lit from top-left)
    for (x, y) in left_set:
        _, lx1 = left_rows[y]
        dist_center = math.hypot((x - 15.0) * 0.85, (y - 10.2) * 1.2)
        if (y in (5, 6) and x <= 6) or (7 <= y <= 10 and x == 2):
            s = 5
        elif x == lx1 and 5 <= y <= 8:
            # Lit overlapping petal crest
            s = 4
        elif dist_center < 4.2:
            s = 1
        elif dist_center < 6.0:
            s = 2
        elif y <= 12 and x <= 10:
            s = 4
        elif y <= 14:
            s = 3
        else:
            s = 2
        if y == 10 and 5 <= x <= 8:
            s = 3
        put(px, x, y, red[s])

    # 3. Right broad petal (shaded away from top-left light)
    for (x, y) in right_set:
        rx0, _ = right_rows[y]
        dist_center = math.hypot((x - 16.0) * 0.85, (y - 10.2) * 1.2)
        if dist_center < 4.2:
            s = 1
        elif x == rx0 and 5 <= y <= 8:
            s = 4 if y <= 6 else 3
        elif y <= 7 and 20 <= x <= 24:
            s = 4
        elif y <= 11 and x <= 26 and dist_center >= 5.8:
            s = 3
        elif y >= 13 and x >= 24:
            s = 1
        elif x >= 28 and y >= 11:
            s = 1
        else:
            s = 2
        put(px, x, y, red[s])

    # Overlap crease shadow cast by front petal onto left & right petals
    for y in range(11, 17):
        fx0, fx1 = front_spans[y][0]
        if (fx0 - 1, y) in left_set:
            put(px, fx0 - 1, y, red[1])
        if (fx0, y - 1) in left_set:
            put(px, fx0, y - 1, red[1])
        if (fx1 + 1, y) in right_set:
            put(px, fx1 + 1, y, red[0] if y >= 14 else red[1])
        if (fx1, y - 1) in right_set:
            put(px, fx1, y - 1, red[1])

    # 4. Front overhanging petal (rises to a lit crest, then drapes down as parasol rim)
    def front_y_bot(x_val: int) -> int:
        if (10 <= x_val <= 14) or (17 <= x_val <= 21):
            return 21
        if x_val in (8, 9, 15, 16, 22, 23):
            return 20
        if x_val in (6, 7, 24, 25):
            return 19
        if x_val in (5, 26):
            return 18
        return 17

    for (x, y) in front_set:
        yb = front_y_bot(x)
        if y == 11:
            s = 1
        elif y == 12:
            s = 1 if 12 <= x <= 19 else 2
        elif y == 13:
            s = 2 if 10 <= x <= 21 else 3
        elif y == 14:
            s = 4 if 7 <= x <= 13 else (3 if x <= 20 else 2)
        elif y in (15, 16):
            # Sunlit upturned parasol crest before folding downward
            if y == 15 and 8 <= x <= 12:
                s = 5
            elif 5 <= x <= 16:
                s = 4
            elif 17 <= x <= 22:
                s = 3
            else:
                s = 2
        else:
            # Downward-draping front parasol valance (Y = 17..21)
            dist_from_bot = yb - y
            if dist_from_bot <= 1:
                s = 2 if x <= 14 else 1
            elif dist_from_bot == 2:
                s = 3 if x <= 15 else 2
            else:
                s = 4 if x <= 13 else (3 if x <= 19 else 2)
        # Central poppy petal cleft crease leading to the scalloped notch
        if x in (15, 16) and 17 <= y <= 19:
            s = max(1, s - 1)
        put(px, x, y, red[s])

    # 5. Clean 1px outer material outline in red[0]
    for (x, y) in canopy_union:
        is_outer = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in canopy_union:
                is_outer = True
                break
        if is_outer:
            put(px, x, y, red[0])

    # 6. Soft recessed crimson cup around the plain dark disc
    cup_ring = [
        (13, 7), (14, 7), (15, 7), (16, 7), (17, 7),
        (12, 8), (13, 8), (18, 8), (19, 8),
        (11, 9), (12, 9), (19, 9), (20, 9),
        (11, 10), (20, 10),
        (11, 11), (12, 11), (19, 11), (20, 11),
        (12, 12), (13, 12), (18, 12), (19, 12),
        (14, 13), (15, 13), (16, 13), (17, 13),
    ]
    for (cx, cy) in cup_ring:
        put(px, cx, cy, red[1])
    for cx in (15, 16, 17):
        put(px, cx, 13, red[0])

    # 7. Plain dark disc flower center (smooth 3/4 oval, zero dots/eyes/face patterns)
    disc_rows = {
        8:  (14, [0, 1, 1, 0]),
        9:  (13, [0, 2, 2, 1, 1, 0]),
        10: (12, [0, 1, 2, 1, 1, 1, 0, 0]),
        11: (13, [0, 1, 1, 1, 0, 0]),
        12: (14, [0, 0, 0, 0]),
    }
    for y, (x0, shades) in disc_rows.items():
        for dx, s in enumerate(shades):
            put(px, x0 + dx, y, ink[s])


def validate_sprite(img: Image.Image) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (32, 48):
        raise ValueError(f"Expected size (32, 48), got {img.size}")
    px = img.load()
    for y in range(48):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    px = img.load()

    # Draw back-to-front layers
    draw_contact_shadow(px)
    draw_lower_stem_and_roots(px)
    draw_upper_stem(px)
    draw_wooden_stool(px)
    draw_poppy_parasol(px)

    validate_sprite(img)
    out_path = os.path.join(out_dir, "fa-poppy-parasol-seat.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()