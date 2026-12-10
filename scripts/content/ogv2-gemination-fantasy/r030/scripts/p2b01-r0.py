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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


VALID_RGBS = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x1, x2, y, rgba):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, rgba)


def vline(img, x, y1, y2, rgba):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})"
                )


def draw_enchanted_paper_boat():
    """32x16 px: Stiff indigo paper boat on flat keel, tall silver center fold,
    two upturned ends, single gold star on the near side."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the flat keel
    draw.rectangle([4, 14, 27, 14], fill=col("pavement", 0))
    draw.rectangle([7, 14, 24, 14], fill=col("ink", 0))
    draw.rectangle([7, 15, 24, 15], fill=col("pavement", 0))
    draw.rectangle([10, 15, 21, 15], fill=col("ink", 0))

    # Geometry profiles for 3/4 top-down origami hull (x in 1..30)
    y_back = {}
    y_front = {}
    y_bot = {}
    for x in range(1, 31):
        d = min(x - 1, 30 - x)
        if d <= 1:
            y_back[x] = 2
        elif d <= 6:
            y_back[x] = 3
        else:
            y_back[x] = 4

        if d == 0:
            y_front[x] = 2
        elif d == 1:
            y_front[x] = 3
        elif d == 2:
            y_front[x] = 4
        elif d <= 4:
            y_front[x] = 5
        elif d <= 6:
            y_front[x] = 6
        elif d <= 9:
            y_front[x] = 7
        else:
            y_front[x] = 8

        if d == 0:
            y_bot[x] = 3
        elif d == 1:
            y_bot[x] = 5
        elif d == 2:
            y_bot[x] = 7
        elif d == 3:
            y_bot[x] = 9
        elif d == 4:
            y_bot[x] = 11
        elif d == 5:
            y_bot[x] = 13
        else:
            y_bot[x] = 14  # Flat keel across x = 7..24

    # 2. Back gunwale & visible 3/4 open boat interior pockets
    for x in range(1, 31):
        yb = y_back[x]
        yf = y_front[x]
        put(img, x, yb, col("navy", 0))
        for y in range(yb + 1, yf):
            if x <= 15:
                # Left pocket shaded away from top-left light, showing origami tuck
                if y == yb + 1:
                    c = col("navy", 2)
                elif y == yb + 1 + max(0, (x - 4) // 3):
                    c = col("navy", 0)
                else:
                    c = col("navy", 1)
            else:
                # Right inner pocket catches top-left light on inner far wall
                if y == yb + 1:
                    c = col("navy", 3) if x >= 21 else col("navy", 2)
                elif y == yb + 1 + max(0, (27 - x) // 3):
                    c = col("navy", 1)
                else:
                    c = col("navy", 2) if x >= 22 else col("navy", 1)
            put(img, x, y, c)

    # 3. Tall silver center fold pyramid rising out of the middle trough
    # Two visible facets: bright left facet (top-left lit) & shaded right facet
    silver_rows = {
        1: [
            (15, col("steel", 1)),
            (16, col("steel", 0)),
        ],
        2: [
            (14, col("steel", 1)),
            (15, col("coolwhite", 5)),
            (16, col("steel", 4)),
            (17, col("steel", 0)),
        ],
        3: [
            (13, col("steel", 1)),
            (14, col("steel", 6)),
            (15, col("coolwhite", 5)),
            (16, col("steel", 4)),
            (17, col("steel", 3)),
            (18, col("steel", 0)),
        ],
        4: [
            (12, col("steel", 0)),
            (13, col("steel", 5)),
            (14, col("steel", 6)),
            (15, col("coolwhite", 5)),
            (16, col("steel", 4)),
            (17, col("steel", 3)),
            (18, col("steel", 2)),
            (19, col("steel", 0)),
        ],
        5: [
            (11, col("steel", 0)),
            (12, col("steel", 5)),
            (13, col("steel", 6)),
            (14, col("steel", 5)),
            (15, col("coolwhite", 5)),
            (16, col("steel", 4)),
            (17, col("steel", 3)),
            (18, col("steel", 2)),
            (19, col("steel", 1)),
            (20, col("steel", 0)),
        ],
        6: [
            (10, col("steel", 0)),
            (11, col("steel", 4)),
            (12, col("steel", 5)),
            (13, col("steel", 6)),
            (14, col("steel", 5)),
            (15, col("steel", 6)),
            (16, col("steel", 3)),
            (17, col("steel", 3)),
            (18, col("steel", 2)),
            (19, col("steel", 2)),
            (20, col("steel", 1)),
            (21, col("steel", 0)),
        ],
        7: [
            (10, col("steel", 0)),
            (11, col("steel", 4)),
            (12, col("steel", 5)),
            (13, col("steel", 5)),
            (14, col("steel", 4)),
            (15, col("steel", 5)),
            (16, col("steel", 3)),
            (17, col("steel", 2)),
            (18, col("steel", 2)),
            (19, col("steel", 1)),
            (20, col("steel", 1)),
            (21, col("steel", 0)),
        ],
    }
    for y, row_pixels in silver_rows.items():
        for x, rgba in row_pixels:
            put(img, x, y, rgba)

    # 4. Stiff indigo near-side hull, upturned ends, origami lower cuff, and flat keel
    for x in range(1, 31):
        yf = y_front[x]
        yb = y_bot[x]
        for y in range(yf, yb + 1):
            is_left_slope_edge = x < 7 and (x == 1 or y >= y_bot[x - 1])
            is_right_slope_edge = x > 24 and (x == 30 or y >= y_bot[x + 1])
            if y == yb or is_left_slope_edge or is_right_slope_edge:
                put(img, x, y, col("navy", 0))
            elif y == yf:
                # Sharp front gunwale paper crease catching top-left light
                if x <= 13:
                    put(img, x, y, col("navy", 5))
                elif x <= 22:
                    put(img, x, y, col("navy", 4))
                else:
                    put(img, x, y, col("navy", 3))
            else:
                # Main near-side hull shading + origami cuff crease
                if y == 12 and 8 <= x <= 23:
                    # Subtle origami fold line above lower cuff
                    c = col("navy", 2) if x <= 15 else col("navy", 1)
                elif y == 13 and 7 <= x <= 24:
                    # Lower folded cuff flap above flat keel
                    if x <= 12:
                        c = col("navy", 4)
                    elif x <= 19:
                        c = col("navy", 3)
                    else:
                        c = col("navy", 2)
                else:
                    if x <= 8:
                        c = col("navy", 4)
                    elif x <= 19:
                        c = col("navy", 3)
                    elif x <= 25:
                        c = col("navy", 2)
                    else:
                        c = col("navy", 1)
                put(img, x, y, c)

    # Extra crisp diagonal origami crease lines near upturned bow & stern
    put(img, 5, 8, col("navy", 5))
    put(img, 6, 9, col("navy", 4))
    put(img, 7, 10, col("navy", 4))
    put(img, 25, 9, col("navy", 1))
    put(img, 24, 10, col("navy", 1))

    # 5. Single gold star on the near side (outlined/beveled with yellow[0])
    star_dark = [
        (12, 10),
        (18, 10),
        (13, 11),
        (17, 11),
        (15, 12),
        (13, 13),
        (14, 13),
        (16, 13),
        (17, 13),
    ]
    for sx, sy in star_dark:
        put(img, sx, sy, col("yellow", 0))

    star_gold = [
        (15, 9, 5),
        (13, 10, 5),
        (14, 10, 5),
        (15, 10, 4),
        (16, 10, 4),
        (17, 10, 3),
        (14, 11, 4),
        (15, 11, 5),
        (16, 11, 3),
        (13, 12, 4),
        (14, 12, 3),
        (16, 12, 2),
        (17, 12, 3),
    ]
    for sx, sy, shade in star_gold:
        put(img, sx, sy, col("yellow", shade))

    return img


def draw_melting_clock_stool():
    """32x32 px: Blue clock dial draped like soft cloth over a squat walnut stool,
    with two thick brass hands on top and the gold rim sagging between front legs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under legs and low sagging clock rim
    for y in range(25, 31):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 0.52:
                put(img, x, y, col("ink", 0))
            elif d <= 1.0:
                put(img, x, y, col("pavement", 0))

    # 2. Back walnut legs & wooden stretcher rungs
    for y in range(15, 25):
        # Back-left leg (x = 8..10)
        put(img, 8, y, col("wood", 0))
        put(img, 9, y, col("wood", 2))
        put(img, 10, y, col("wood", 0))
        # Back-right leg (x = 21..23)
        put(img, 21, y, col("wood", 0))
        put(img, 22, y, col("wood", 1))
        put(img, 23, y, col("wood", 0))
    hline(img, 8, 10, 25, col("wood", 0))
    hline(img, 21, 23, 25, col("wood", 0))

    # Cross stretchers connecting front & back legs
    hline(img, 9, 22, 19, col("wood", 0))
    for x in range(9, 23):
        put(img, x, 20, col("wood", 2) if x < 16 else col("wood", 1))
    hline(img, 9, 22, 21, col("wood", 0))

    # Side stretchers
    hline(img, 6, 9, 20, col("wood", 0))
    hline(img, 6, 9, 21, col("wood", 3))
    hline(img, 6, 9, 22, col("wood", 0))

    hline(img, 22, 25, 20, col("wood", 0))
    hline(img, 22, 25, 21, col("wood", 1))
    hline(img, 22, 25, 22, col("wood", 0))

    # 3. Squat walnut stool seat top (y = 6..12) and thick front apron (y = 12..15)
    seat_bounds = {
        6: (6, 25),
        7: (4, 27),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (4, 27),
        15: (5, 26),
    }
    stool_pixels = set()
    for y, (sx1, sx2) in seat_bounds.items():
        for x in range(sx1, sx2 + 1):
            stool_pixels.add((x, y))

    for x, y in stool_pixels:
        is_edge = any(
            (x + dx, y + dy) not in stool_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("wood", 0))
        elif y <= 11:
            # Top plane of walnut stool with subtle wood grain
            if x <= 10:
                c = col("wood", 6) if (x + y) % 4 == 0 else col("wood", 5)
            elif x <= 19:
                c = col("wood", 4)
            else:
                c = col("wood", 4) if (x + y) % 5 == 0 else col("wood", 3)
            put(img, x, y, c)
        elif y == 12:
            # Front bevel highlight of walnut seat
            if x <= 10:
                put(img, x, y, col("wood", 6))
            elif x <= 20:
                put(img, x, y, col("wood", 5))
            else:
                put(img, x, y, col("wood", 4))
        else:
            # Front thickness / apron of walnut seat
            if x <= 9:
                c = col("wood", 4) if y == 13 else col("wood", 3)
            elif x <= 21:
                c = col("wood", 3) if y == 13 else col("wood", 2)
            else:
                c = col("wood", 2) if y == 13 else col("wood", 1)
            put(img, x, y, c)

    # 4. Squat turned walnut front legs (left: x=4..8, right: x=23..27, y=15..28)
    hline(img, 4, 8, 15, col("wood", 0))
    for y in range(16, 28):
        put(img, 4, y, col("wood", 0))
        if y == 22:
            # Turned wood groove detail
            put(img, 5, y, col("wood", 4))
            put(img, 6, y, col("wood", 2))
            put(img, 7, y, col("wood", 1))
        elif y in (16, 17, 18, 23):
            put(img, 5, y, col("wood", 6))
            put(img, 6, y, col("wood", 5))
            put(img, 7, y, col("wood", 3))
        else:
            put(img, 5, y, col("wood", 5))
            put(img, 6, y, col("wood", 4))
            put(img, 7, y, col("wood", 3))
        put(img, 8, y, col("wood", 0))
    put(img, 4, 27, col("wood", 0))
    put(img, 8, 27, col("wood", 0))
    hline(img, 5, 7, 28, col("wood", 0))

    hline(img, 23, 27, 15, col("wood", 0))
    for y in range(16, 28):
        put(img, 23, y, col("wood", 0))
        if y == 22:
            put(img, 24, y, col("wood", 2))
            put(img, 25, y, col("wood", 1))
            put(img, 26, y, col("wood", 1))
        elif y in (16, 17, 23):
            put(img, 24, y, col("wood", 4))
            put(img, 25, y, col("wood", 3))
            put(img, 26, y, col("wood", 1))
        else:
            put(img, 24, y, col("wood", 3))
            put(img, 25, y, col("wood", 2))
            put(img, 26, y, col("wood", 1))
        put(img, 27, y, col("wood", 0))
    hline(img, 24, 26, 28, col("wood", 0))

    # 5. Melting clock silhouette: top oval draping smoothly into sagging cloth tongue
    clock_spans = {
        4: (11, 20),
        5: (9, 22),
        6: (8, 23),
        7: (7, 24),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (7, 24),
        12: (8, 23),
        13: (9, 22),
        14: (9, 22),
        15: (10, 21),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (11, 21),
        21: (11, 20),
        22: (11, 20),
        23: (11, 20),
        24: (12, 19),
        25: (12, 19),
        26: (13, 18),
        27: (14, 17),
    }

    # Cast contact shadow from draped clock onto exposed walnut seat wings
    for y in range(7, 15):
        xl, xr = clock_spans[y]
        if (xl - 1, y) in stool_pixels:
            put(img, xl - 1, y, col("wood", 1) if y <= 11 else col("wood", 0))
        if (xr + 1, y) in stool_pixels:
            put(img, xr + 1, y, col("wood", 0))

    clock_mask = set()
    for y, (xl, xr) in clock_spans.items():
        for x in range(xl, xr + 1):
            clock_mask.add((x, y))

    # Dial interior mask (shrunk inside the thick gold rim)
    dial_spans = {
        6: (11, 20),
        7: (9, 22),
        8: (9, 22),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (10, 21),
        13: (11, 20),
        14: (11, 20),
        15: (12, 19),
        16: (12, 19),
        17: (12, 19),
        18: (12, 19),
        19: (12, 19),
        20: (13, 19),
        21: (13, 18),
        22: (13, 18),
        23: (13, 18),
        24: (14, 17),
    }
    dial_mask = set()
    for y, (dxl, dxr) in dial_spans.items():
        for x in range(dxl, dxr + 1):
            dial_mask.add((x, y))

    # Render Gold Rim (top bezel + heavy sagging rim loop between front legs)
    for x, y in clock_mask:
        if (x, y) in dial_mask:
            continue
        is_outer = any(
            (x + dx, y + dy) not in clock_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            put(img, x, y, col("yellow", 0))
        else:
            # Metallic gold shading with top-left light, bend glints, & bottom pool
            if y <= 11:
                if x + y <= 21:
                    c = col("yellow", 5)
                elif x <= 16:
                    c = col("yellow", 4)
                elif x <= 21:
                    c = col("yellow", 3)
                else:
                    c = col("yellow", 2)
            elif y in (12, 13, 14):
                # Rollover bend over front stool edge
                c = col("yellow", 5) if x < 16 else col("yellow", 3)
            elif y >= 25:
                # Heavy sagging bottom U-rim catching light on upper inner curve
                if y == 25 and 13 <= x <= 16:
                    c = col("yellow", 5)
                elif x <= 15:
                    c = col("yellow", 4)
                else:
                    c = col("yellow", 2)
            else:
                # Vertical hanging rim sides
                if x < 15:
                    c = col("yellow", 4) if y <= 19 else col("yellow", 3)
                else:
                    c = col("yellow", 2) if y <= 20 else col("yellow", 1)
            put(img, x, y, c)

    # Render Blue Clock Dial (flat top plane + rollover crease + soft vertical cloth pleats)
    for x, y in dial_mask:
        if y == 6:
            # Inner bezel recess shadow on top-left
            c = col("blue", 2) if x <= 15 else col("blue", 3)
        elif y <= 11:
            # Top plane of clock dial
            if x + y <= 21:
                c = col("blue", 5)
            elif x + y <= 28:
                c = col("blue", 4)
            else:
                c = col("blue", 3)
        elif y == 12:
            # Soft cloth highlight rolling over the stool front edge
            c = col("blue", 5) if x <= 17 else col("blue", 4)
        elif y == 13:
            c = col("blue", 4) if x <= 17 else col("blue", 3)
        else:
            # Vertical draping cloth folds sagging down between front legs
            if x in (12, 13):
                c = col("blue", 3) if y <= 19 else col("blue", 2)
            elif x == 14:
                c = col("blue", 4) if y <= 17 else col("blue", 3)
            elif x in (15, 16):
                c = col("blue", 1) if y <= 22 else col("blue", 0)
            elif x in (17, 18):
                c = col("blue", 2) if y <= 20 else col("blue", 1)
            else:
                c = col("blue", 1)
        put(img, x, y, c)

    # Subtle inner rim shadow pixels where vertical gold rim meets blue cloth
    for y in range(15, 24):
        dxl, dxr = dial_spans[y]
        put(img, dxr, y, col("blue", 0))

    # Crisp clock dial hour ticks (top ticks + stretched melting ticks on front sag)
    top_ticks = [
        (15, 7, 5),
        (16, 7, 5),
        (11, 7, 5),
        (20, 7, 4),
        (9, 10, 5),
        (22, 10, 4),
    ]
    for tx, ty, shade in top_ticks:
        put(img, tx, ty, col("coolwhite", shade))

    melting_ticks = [
        (13, 17, 3),
        (13, 18, 3),
        (15, 21, 3),
        (15, 22, 2),
        (16, 23, 2),
        (18, 17, 2),
        (18, 18, 2),
    ]
    for tx, ty, shade in melting_ticks:
        put(img, tx, ty, col("coolwhite", shade))

    # 6. Two thick brass hands on top plane (outlined with dark brass orange[0])
    brass_outline = [
        # Hand 1 (up-left) outline
        (9, 7),
        (9, 8),
        (10, 9),
        (11, 9),
        (12, 10),
        (13, 10),
        (14, 11),
        # Center pivot shadow
        (15, 11),
        (16, 11),
        # Hand 2 (right / down-right) outline
        (17, 12),
        (18, 12),
        (19, 12),
        (20, 13),
        (21, 13),
        (22, 11),
        (22, 12),
    ]
    for bx, by in brass_outline:
        put(img, bx, by, col("orange", 0))

    # Hand 1: thick 2px brass hour hand pointing up-left
    hand1_pixels = [
        (10, 7, "yellow", 5),
        (11, 7, "yellow", 5),
        (12, 8, "yellow", 4),
        (13, 8, "orange", 5),
        (14, 9, "orange", 5),
        (10, 8, "orange", 4),
        (11, 8, "orange", 4),
        (12, 9, "orange", 3),
        (13, 9, "orange", 3),
        (14, 10, "orange", 3),
    ]
    # Hand 2: thick 2px brass minute hand pointing right/down-right across top
    hand2_pixels = [
        (17, 10, "yellow", 4),
        (18, 10, "orange", 5),
        (19, 10, "orange", 4),
        (20, 11, "orange", 4),
        (21, 11, "orange", 4),
        (17, 11, "orange", 3),
        (18, 11, "orange", 3),
        (19, 11, "orange", 2),
        (20, 12, "orange", 2),
        (21, 12, "orange", 2),
    ]
    # Center brass cap pin
    hub_pixels = [
        (15, 9, "yellow", 5),
        (16, 9, "yellow", 4),
        (15, 10, "orange", 4),
        (16, 10, "orange", 3),
    ]
    for bx, by, ramp, shade in hand1_pixels + hand2_pixels + hub_pixels:
        put(img, bx, by, col(ramp, shade))

    return img


def draw_wishing_well_teacup():
    """32x32 px: Giant cobalt teacup sitting flat on its saucer, with a wedge cut
    from the front to expose a cream seat cushion and a round handle rising on the right."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the saucer
    for y in range(25, 31):
        for x in range(2, 26):
            d = ((x - 13.5) / 11.8) ** 2 + ((y - 28.0) / 2.3) ** 2
            if d <= 0.55:
                put(img, x, y, col("ink", 0))
            elif d <= 1.0:
                put(img, x, y, col("pavement", 0))

    # 2. Cobalt saucer sitting flat at base (cx=13.5, cy=23.6, rx=12.5, ry=4.5)
    saucer_mask = set()
    for y in range(19, 29):
        for x in range(1, 27):
            d = ((x - 13.5) / 12.5) ** 2 + ((y - 23.6) / 4.5) ** 2
            if d <= 1.0:
                saucer_mask.add((x, y))

    for x, y in saucer_mask:
        is_edge = any(
            (x + dx, y + dy) not in saucer_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        d = ((x - 13.5) / 12.5) ** 2 + ((y - 23.6) / 4.5) ** 2
        if is_edge:
            put(img, x, y, col("blue", 0))
        elif d <= 0.52:
            # Inner saucer well shaded underneath teacup base
            put(img, x, y, col("blue", 1) if x < 13 else col("blue", 0))
        else:
            # Upturned glazed cobalt saucer lip with porcelain sheen
            if x <= 8 and y <= 24:
                c = col("coolwhite", 4) if d > 0.78 and y in (22, 23) else col("blue", 5)
            elif x <= 15:
                c = col("blue", 5) if y == 26 and d > 0.65 else col("blue", 4)
            elif x <= 20:
                c = col("blue", 3)
            else:
                c = col("blue", 2)
            put(img, x, y, c)

    # 3. Round cobalt handle rising on the right (x=22..30, y=6..18)
    # Circular loop centered at (25.8, 11.8) rising up to y=7 with clear open center hole
    handle_mask = set()
    for y in range(6, 19):
        for x in range(22, 31):
            dist_out = math.hypot((x - 25.7) / 4.5, (y - 11.8) / 5.0)
            dist_in = math.hypot((x - 26.0) / 2.0, (y - 12.0) / 2.4)
            if dist_out <= 1.0 and dist_in >= 1.0:
                handle_mask.add((x, y))

    for x, y in handle_mask:
        is_edge = any(
            (x + dx, y + dy) not in handle_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("blue", 0))
        else:
            if y <= 8:
                c = col("coolwhite", 4) if (x, y) == (26, 8) else col("blue", 5)
            elif y <= 11:
                c = col("blue", 4)
            elif y <= 14:
                c = col("blue", 3)
            else:
                c = col("blue", 2) if x >= 27 else col("blue", 1)
            put(img, x, y, c)

    # 4. Giant cobalt teacup 3D geometry (cx=13.5, top rim cy=8.5, flat base at y=25)
    def cup_hw(y_val):
        if y_val <= 8.5:
            val = 1.0 - ((y_val - 8.5) / 4.3) ** 2
            return 10.5 * math.sqrt(max(0.0, val))
        t = min(1.0, (y_val - 8.5) / 15.0)
        return 10.5 - 3.3 * (t ** 1.45)

    cup_mask = set()
    for y in range(4, 26):
        for x in range(3, 25):
            if y <= 8:
                if ((x - 13.5) / 10.5) ** 2 + ((y - 8.5) / 4.3) ** 2 <= 1.0:
                    cup_mask.add((x, y))
            elif y <= 23:
                if abs(x - 13.5) <= cup_hw(y):
                    cup_mask.add((x, y))
            else:
                if ((x - 13.5) / 7.3) ** 2 + ((y - 23.0) / 2.2) ** 2 <= 1.0:
                    cup_mask.add((x, y))

    # Front wedge cutout bounds (tapered architectural slice removed from front wall)
    def wedge_span(y_val):
        if 10 <= y_val <= 12:
            return (9, 18)
        if 13 <= y_val <= 19:
            return (10, 17)
        if 20 <= y_val <= 22:
            return (11, 16)
        return None

    # 4A. Back rim & hollow cobalt cup interior (before cushion & front walls)
    for y in range(4, 16):
        for x in range(3, 25):
            if (x, y) not in cup_mask:
                continue
            d_top_out = ((x - 13.5) / 10.5) ** 2 + ((y - 8.5) / 4.3) ** 2
            d_top_in = ((x - 13.5) / 8.5) ** 2 + ((y - 8.8) / 3.0) ** 2
            if d_top_out <= 1.0 and d_top_in > 1.0 and y <= 10:
                # Top porcelain rim of teacup
                is_outer = any(
                    (x + dx, y + dy) not in cup_mask
                    for dx, dy in ((-1, 0), (1, 0), (0, -1))
                )
                if is_outer:
                    put(img, x, y, col("blue", 0))
                elif x <= 13:
                    c = col("coolwhite", 4) if y == 5 and 8 <= x <= 12 else col("blue", 5)
                    put(img, x, y, c)
                else:
                    put(img, x, y, col("blue", 4) if x <= 19 else col("blue", 3))
            elif d_top_in <= 1.0 or (9 <= y <= 15 and abs(x - 13.5) <= 8.4):
                # Hollow interior back wall (shaded on inner-left, lit on inner-right)
                if y == 6 or (y == 7 and (x <= 7 or x >= 20)):
                    put(img, x, y, col("blue", 0))
                elif x <= 8:
                    put(img, x, y, col("blue", 0) if y <= 8 else col("blue", 1))
                elif x <= 12:
                    put(img, x, y, col("blue", 1))
                elif x <= 16:
                    put(img, x, y, col("blue", 2))
                elif x <= 20:
                    put(img, x, y, col("blue", 3))
                else:
                    put(img, x, y, col("blue", 4))

    # 4B. Plump cream seat cushion inside the teacup (top plane + exposed front bolster)
    cushion_mask = set()
    for y in range(11, 23):
        for x in range(6, 22):
            # Top oval plane of cushion inside cup
            in_top = ((x - 13.5) / 7.8) ** 2 + ((y - 14.3) / 3.2) ** 2 <= 1.0
            # Thick front bolster volume extending down to cup floor at y=22
            in_bolster = 14 <= y <= 22 and abs(x - 13.5) <= 7.2
            if in_top or in_bolster:
                cushion_mask.add((x, y))

    for x, y in cushion_mask:
        is_top_back_edge = (x, y - 1) not in cushion_mask and y <= 13
        if is_top_back_edge or y == 22:
            put(img, x, y, col("cream", 0))
        elif y <= 16:
            # Plush domed top surface of cream seat cushion
            if x <= 11 and y <= 14:
                c = col("cream", 6) if x >= 8 and y >= 12 else col("cream", 5)
            elif x <= 15:
                c = col("cream", 5) if y <= 14 else col("cream", 4)
            elif x <= 18:
                c = col("cream", 4)
            else:
                c = col("cream", 3)
            put(img, x, y, c)
        elif y == 17:
            # Front rounded piping seam of cushion exposed inside wedge
            if x <= 12:
                put(img, x, y, col("cream", 6))
            elif x <= 15:
                put(img, x, y, col("cream", 5))
            else:
                put(img, x, y, col("cream", 4))
        elif y in (18, 19):
            # Plump vertical front face of cushion
            if x <= 12:
                put(img, x, y, col("cream", 4))
            elif x <= 15:
                put(img, x, y, col("cream", 3))
            else:
                put(img, x, y, col("cream", 2))
        else:
            # Lower tucked shadow of cushion bolster (y = 20..21)
            put(img, x, y, col("cream", 2) if x <= 12 and y == 20 else col("cream", 1))

    # Central tufted button dimple on the cream cushion top plane
    put(img, 13, 14, col("cream", 1))
    put(img, 14, 14, col("cream", 2))
    put(img, 13, 15, col("cream", 5))
    put(img, 14, 15, col("cream", 6))
    put(img, 12, 13, col("cream", 3))
    put(img, 15, 13, col("cream", 3))

    # 4C. Front cobalt teacup walls flanking the front wedge cutout + solid cup base
    front_wall_mask = set()
    for x, y in cup_mask:
        d_top_in = ((x - 13.5) / 8.5) ** 2 + ((y - 8.8) / 3.0) ** 2
        if y <= 9 and (y < 8 or d_top_in <= 1.0):
            continue
        if y == 10 and d_top_in <= 1.0:
            continue
        w_span = wedge_span(y)
        if w_span is not None and w_span[0] <= x <= w_span[1]:
            continue
        front_wall_mask.add((x, y))

    for x, y in front_wall_mask:
        is_cup_outer = any(
            (x + dx, y + dy) not in cup_mask
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        w_span = wedge_span(y)
        is_left_cut = w_span is not None and x == w_span[0] - 1
        is_right_cut_inner = w_span is not None and x == w_span[1] + 1
        is_right_cut_face = w_span is not None and x == w_span[1] + 2
        is_wedge_floor_lip = y == 23 and 10 <= x <= 17

        if is_cup_outer:
            put(img, x, y, col("blue", 0))
        elif is_left_cut:
            # Left cut edge outlining cobalt wall against cream cushion
            if y in (10, 11):
                put(img, x, y, col("coolwhite", 3))
            else:
                put(img, x, y, col("blue", 0))
        elif is_right_cut_inner:
            # Inner corner of right cut wall against cushion
            put(img, x, y, col("coolwhite", 0))
        elif is_right_cut_face:
            # Lit 3/4 cross-section thickness of the cut porcelain teacup wall
            put(img, x, y, col("coolwhite", 5) if y <= 16 else col("coolwhite", 4))
        elif is_wedge_floor_lip:
            # Porcelain floor lip directly beneath the exposed cushion
            put(img, x, y, col("blue", 4) if x <= 13 else col("blue", 3))
        else:
            # Glossy curved cobalt teacup exterior shading (top-left light)
            # Re-add top-front rim highlight on left & right shoulders of the wedge
            d_top_out = ((x - 13.5) / 10.5) ** 2 + ((y - 8.5) / 4.3) ** 2
            if y <= 12 and d_top_out <= 1.0:
                if x < 13:
                    c = col("blue", 5)
                else:
                    c = col("blue", 4) if x <= 20 else col("blue", 3)
            elif x <= 5:
                c = col("blue", 4)
            elif x == 6:
                c = col("coolwhite", 5) if 12 <= y <= 15 else col("blue", 5)
            elif x <= 8:
                c = col("blue", 4) if y <= 14 else col("blue", 3)
            elif x <= 14:
                c = col("blue", 3) if y <= 23 else col("blue", 2)
            elif x <= 19:
                c = col("blue", 2)
            else:
                c = col("blue", 1)
            put(img, x, y, c)

    # Ensure top rim cut end-caps on both sides of the front wedge are cleanly outlined
    put(img, 8, 10, col("blue", 0))
    put(img, 9, 12, col("blue", 0))
    put(img, 19, 10, col("blue", 0))
    put(img, 19, 11, col("coolwhite", 5))
    put(img, 18, 11, col("coolwhite", 0))

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-enchanted-paper-boat", (32, 16), draw_enchanted_paper_boat()),
        ("fa-melting-clock-stool", (32, 32), draw_melting_clock_stool()),
        ("fa-wishing-well-teacup", (32, 32), draw_wishing_well_teacup()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()