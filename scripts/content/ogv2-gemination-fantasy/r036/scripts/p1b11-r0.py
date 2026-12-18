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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Color {(r, g, b)} at pixel index {idx} is not in palette")


def draw_stoneware_cider_jug():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow (opaque dark ramp pixels)
    for y in range(26, 31):
        for x in range(5, 25):
            d = ((x - 14.8) / 9.2) ** 2 + ((y - 28.2) / 2.1) ** 2
            if d <= 0.55:
                put(img, x, y, PAL["ink"][0])
            elif d <= 1.0:
                put(img, x, y, PAL["pavement"][0])

    # 2. Squat wide-bellied stoneware jug silhouette (centered around x=14)
    row_spans = {
        6: (9, 19),
        7: (7, 21),
        8: (6, 22),
        9: (5, 23),
        10: (4, 24),
        11: (4, 24),
        12: (3, 25),
        13: (3, 25),
        14: (3, 25),
        15: (3, 25),
        16: (3, 25),
        17: (3, 25),
        18: (3, 25),
        19: (3, 25),
        20: (3, 25),
        21: (4, 24),
        22: (4, 24),
        23: (5, 23),
        24: (6, 22),
        25: (7, 21),
        26: (8, 20),
        27: (10, 18),
        28: (12, 16),
    }

    body_pixels = set()
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            body_pixels.add((x, y))

    # 3/4 top-down glaze boundary between cream-glazed shoulder and wide russet belly
    def glaze_boundary(x):
        nx = max(-1.0, min(1.0, (x - 14.0) / 11.4))
        base = 12.6 + 4.4 * math.sqrt(max(0.0, 1.0 - nx * nx))
        # Subtle dipped stoneware glaze irregularity
        drip = 0.7 if x in (10, 11, 16) else (0.3 if x in (9, 15, 17) else 0.0)
        return int(round(base + drip))

    for x, y in body_pixels:
        is_outline = any(
            (nx, ny) not in body_pixels
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        gy = glaze_boundary(x)

        if y <= gy:
            # Cream-glazed shoulder (top plane + upper curved dome)
            if is_outline:
                put(img, x, y, PAL["cream"][0])
            else:
                dx = (x - 10.2) / 10.5
                dy = (y - 10.2) / 7.2
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.24:
                    col = PAL["cream"][6]
                elif dist < 0.48:
                    col = PAL["cream"][5]
                elif dist < 0.78:
                    col = PAL["cream"][4]
                elif dist < 1.08:
                    col = PAL["cream"][3]
                elif dist < 1.34:
                    col = PAL["cream"][2]
                else:
                    col = PAL["cream"][1]

                # Thick glaze bead right along the dipped edge
                if y == gy:
                    col = PAL["cream"][3] if x < 12 else (PAL["cream"][2] if x < 18 else PAL["cream"][1])
                put(img, x, y, col)
        else:
            # Wide russet stoneware belly
            if is_outline:
                put(img, x, y, PAL["aka"][0])
            else:
                nx = (x - 14.0) / 11.2
                ny = (y - 19.0) / 8.5
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.55)))
                # Top-left directional light
                light = -0.56 * nx - 0.42 * ny + 0.71 * nz

                if light > 0.84 and 17 <= y <= 21 and 7 <= x <= 10:
                    col = PAL["aka"][6]
                elif light > 0.68:
                    col = PAL["aka"][5]
                elif light > 0.48:
                    col = PAL["aka"][4]
                elif light > 0.26:
                    col = PAL["aka"][3]
                elif light > 0.04:
                    col = PAL["aka"][2]
                else:
                    col = PAL["aka"][1]

                # Subtle wheel-thrown ceramic rib rings and right-edge bounce light
                arc_y = int(round(20.2 + 2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
                if y == arc_y and 6 <= x <= 21 and col in (PAL["aka"][3], PAL["aka"][4]):
                    col = PAL["aka"][5] if x < 13 else PAL["aka"][2]
                if x == row_spans[y][1] - 1 and 16 <= y <= 23:
                    col = PAL["aka"][2]
                if y >= 27:
                    col = PAL["aka"][1]
                put(img, x, y, col)

    # 3. Thick loop handle rising above the wide russet belly (with crisp transparent loop hole)
    handle_rows = {
        2: [21, 22, 23, 24, 25],
        3: [19, 20, 21, 22, 23, 24, 25, 26, 27],
        4: [18, 19, 20, 21, 24, 25, 26, 27, 28],
        5: [18, 19, 20, 25, 26, 27, 28, 29],
        6: [25, 26, 27, 28, 29],
        7: [25, 26, 27, 28, 29],
        8: [25, 26, 27, 28, 29],
        9: [25, 26, 27, 28, 29],
        10: [25, 26, 27, 28, 29],
        11: [25, 26, 27, 28],
        12: [24, 25, 26, 27, 28],
        13: [23, 24, 25, 26, 27],
        14: [23, 24, 25, 26],
        15: [23, 24, 25],
    }
    handle_pixels = {(x, y) for y, xs in handle_rows.items() for x in xs}

    for x, y in handle_pixels:
        ext_outline = any(
            (nx, ny) not in handle_pixels and (nx, ny) not in body_pixels
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if ext_outline and not (x == 18 and y in (4, 5)):
            put(img, x, y, PAL["cha"][0])
        else:
            # Shade thick arched strap handle
            if y == 3 and 20 <= x <= 25:
                col = PAL["cha"][6] if x <= 23 else PAL["cha"][5]
            elif y == 4 and x in (19, 20, 25, 26):
                col = PAL["cha"][5]
            elif x == 26 and 5 <= y <= 11:
                col = PAL["cha"][5] if y <= 8 else PAL["cha"][4]
            elif x == 27 and 4 <= y <= 12:
                col = PAL["cha"][4] if y <= 8 else PAL["cha"][3]
            elif x == 28 and 5 <= y <= 10:
                col = PAL["cha"][2]
            elif y >= 13:
                if x == 23 and y in (14, 15):
                    col = PAL["cha"][1]
                elif x in (24, 25) and y == 13:
                    col = PAL["cha"][5]
                elif x == 24 and y == 14:
                    col = PAL["cha"][4]
                else:
                    col = PAL["cha"][2]
            else:
                col = PAL["cha"][3]
            put(img, x, y, col)

    # Subtle contact shadow under handle root on belly
    put(img, 23, 16, PAL["aka"][1])
    put(img, 24, 16, PAL["aka"][0])

    # 4. Small open brown neck centered atop the cream-glazed shoulder (x=10..18, y=3..9)
    # Soft glaze shadow ring where neck meets cream shoulder
    for x in range(11, 18):
        put(img, x, 9, PAL["cream"][1] if x in (11, 17) else PAL["cha"][1])
    put(img, 13, 9, PAL["cha"][2])
    put(img, 14, 9, PAL["cha"][2])

    # Short cylindrical brown neck collar (y=7..8)
    for y in (7, 8):
        put(img, 11, y, PAL["cha"][0])
        put(img, 12, y, PAL["cha"][5] if y == 8 else PAL["cha"][4])
        put(img, 13, y, PAL["cha"][4] if y == 8 else PAL["cha"][3])
        put(img, 14, y, PAL["cha"][3] if y == 8 else PAL["cha"][2])
        put(img, 15, y, PAL["cha"][2])
        put(img, 16, y, PAL["cha"][1])
        put(img, 17, y, PAL["cha"][0])

    # Rolled brown stoneware rim & dark open mouth (3/4 ellipse y=3..6)
    draw.line([(11, 3), (17, 3)], fill=PAL["cha"][0])
    for x in range(12, 16):
        put(img, x, 3, PAL["cha"][0])

    for y in (4, 5):
        put(img, 10, y, PAL["cha"][0])
        put(img, 18, y, PAL["cha"][0])
        put(img, 11, y, PAL["cha"][5] if y == 4 else PAL["cha"][6])
        put(img, 17, y, PAL["cha"][3])

    # Open dark interior hole of the neck
    for x in range(12, 17):
        put(img, x, 4, PAL["ink"][0])
    for x in range(12, 15):
        put(img, x, 5, PAL["ink"][0])
    put(img, 15, 5, PAL["cha"][1])
    put(img, 16, 5, PAL["cha"][2])

    # Front lip highlight of open brown neck (y=6)
    put(img, 10, 6, PAL["cha"][0])
    put(img, 11, 6, PAL["cha"][5])
    put(img, 12, 6, PAL["cha"][6])
    put(img, 13, 6, PAL["cha"][6])
    put(img, 14, 6, PAL["cha"][5])
    put(img, 15, 6, PAL["cha"][4])
    put(img, 16, 6, PAL["cha"][3])
    put(img, 17, 6, PAL["cha"][2])
    put(img, 18, 6, PAL["cha"][0])

    return img


def draw_campfire_popcorn_basket():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    rng = random.Random(42)

    # 1. Basket silhouette (broad round domed iron mesh body at left end: x=2..23, y=1..12)
    basket_spans = {
        1: (9, 16),
        2: (6, 19),
        3: (5, 20),
        4: (4, 21),
        5: (3, 22),
        6: (2, 23),
        7: (2, 23),
        8: (2, 23),
        9: (3, 22),
        10: (4, 21),
        11: (6, 19),
        12: (8, 17),
    }
    basket_pixels = set()
    for y, (xl, xr) in basket_spans.items():
        for x in range(xl, xr + 1):
            basket_pixels.add((x, y))

    # Ground contact shadow directly beneath the belly & two low feet (leaving gap y=14..15 clear between feet)
    for x in range(9, 17):
        put(img, x, 13, PAL["pavement"][0] if x in (9, 16) else PAL["ink"][0])
    for fx in (5, 17):
        put(img, fx, 15, PAL["pavement"][0])
        put(img, fx + 1, 15, PAL["ink"][0])
        put(img, fx + 2, 15, PAL["ink"][0])
        put(img, fx + 3, 15, PAL["pavement"][0])

    # 2. Fill interior with chunky white popped corn puffs + overlay domed iron wire mesh
    for x, y in basket_pixels:
        is_outline = any(
            (nx, ny) not in basket_pixels
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            put(img, x, y, PAL["steel"][0])
            continue

        nx = (x - 12.5) / 10.5
        ny = (y - 6.5) / 5.5
        light = -0.52 * nx - 0.62 * ny + 0.58

        # Diagonal iron wire mesh lattice leaving 5-pixel '+' windows of white popped corn
        w1 = (x + y) % 4 == 0
        w2 = (x - y) % 4 == 0

        if w1 or w2:
            if w1 and w2:
                col = PAL["steel"][5] if light > 0.50 else (PAL["steel"][4] if light > 0.15 else PAL["steel"][2])
            else:
                col = PAL["steel"][3] if light > 0.45 else (PAL["steel"][2] if light > 0.12 else PAL["steel"][1])
            put(img, x, y, col)
        else:
            # Fluffy white popped corn kernels with golden buttery crevices
            is_center = ((x + y) % 4 == 2) and ((x - y) % 4 == 2)
            butter_spot = ((x * 5 + y * 3) % 7 == 0) or (rng.random() < 0.08)
            if is_center:
                col = PAL["white"][6] if light > 0.25 else PAL["white"][5]
            elif butter_spot:
                col = PAL["yellow"][4] if light > 0.35 else PAL["cream"][3]
            else:
                if light > 0.55:
                    col = PAL["white"][6]
                elif light > 0.30:
                    col = PAL["white"][5]
                elif light > 0.08:
                    col = PAL["white"][4]
                else:
                    col = PAL["white"][3]
            put(img, x, y, col)

    # Top wire lid crown loop hint (x=11..14, y=1)
    put(img, 11, 1, PAL["steel"][0])
    put(img, 12, 1, PAL["steel"][5])
    put(img, 13, 1, PAL["steel"][4])
    put(img, 14, 1, PAL["steel"][0])

    # 3. 3/4 top-down equatorial iron rim hoop separating upper mesh dome and lower mesh bowl
    for x in range(3, 23):
        t = abs(x - 12.5) / 10.0
        if t > 0.82:
            yr = 6
        elif t > 0.52:
            yr = 7
        else:
            yr = 8
        top_shade = PAL["steel"][5] if x <= 9 else (PAL["steel"][4] if x <= 16 else PAL["steel"][3])
        bot_shade = PAL["steel"][1] if x <= 15 else PAL["steel"][0]
        put(img, x, yr, top_shade)
        put(img, x, yr + 1, bot_shade)

    # 4. Two low iron feet protruding cleanly under the basket (x=5..8 and x=17..20, y=12..14)
    # Left foot
    put(img, 5, 12, PAL["steel"][0])
    put(img, 6, 12, PAL["steel"][4])
    put(img, 7, 12, PAL["steel"][3])
    put(img, 5, 13, PAL["steel"][0])
    put(img, 6, 13, PAL["steel"][5])
    put(img, 7, 13, PAL["steel"][2])
    put(img, 8, 13, PAL["steel"][0])
    put(img, 5, 14, PAL["steel"][0])
    put(img, 6, 14, PAL["steel"][3])
    put(img, 7, 14, PAL["steel"][1])
    put(img, 8, 14, PAL["steel"][0])

    # Right foot
    put(img, 18, 12, PAL["steel"][3])
    put(img, 19, 12, PAL["steel"][2])
    put(img, 20, 12, PAL["steel"][0])
    put(img, 17, 13, PAL["steel"][0])
    put(img, 18, 13, PAL["steel"][4])
    put(img, 19, 13, PAL["steel"][2])
    put(img, 20, 13, PAL["steel"][0])
    put(img, 17, 14, PAL["steel"][0])
    put(img, 18, 14, PAL["steel"][2])
    put(img, 19, 14, PAL["steel"][1])
    put(img, 20, 14, PAL["steel"][0])

    # 5. Twin iron wire shank & iron ferrule clamping collar (x=23..27, y=5..10)
    for x in range(23, 26):
        put(img, x, 5, PAL["steel"][0])
        put(img, x, 6, PAL["steel"][5] if x < 25 else PAL["steel"][4])
        put(img, x, 7, PAL["steel"][1])
        put(img, x, 8, PAL["steel"][3] if x < 25 else PAL["steel"][2])
        put(img, x, 9, PAL["steel"][0])

    for x in (26, 27):
        put(img, x, 5, PAL["steel"][0])
        put(img, x, 6, PAL["steel"][5] if x == 26 else PAL["steel"][4])
        put(img, x, 7, PAL["steel"][4] if x == 26 else PAL["steel"][3])
        put(img, x, 8, PAL["steel"][2])
        put(img, x, 9, PAL["steel"][1])
        put(img, x, 10, PAL["steel"][0])

    # 6. Long split-wood handle (x=28..46, y=5..11) with top plane, front face, lengthwise split & notched tip
    for x in range(28, 46):
        put(img, x, 5, PAL["wood"][0])
        put(img, x, 11, PAL["wood"][0])

        # Upper wooden half: 3/4 top plane (y=6) + bevel (y=7)
        if x in (32, 33, 39, 40):
            top_c = PAL["wood"][5]
        elif x < 38:
            top_c = PAL["cedar"][5]
        else:
            top_c = PAL["wood"][6]
        put(img, x, 6, top_c)
        put(img, x, 7, PAL["wood"][5] if x < 37 else PAL["wood"][4])

        # Central lengthwise split cleft with iron tang & 3 rivets (y=8)
        if x == 45:
            put(img, x, 8, PAL["wood"][0])
        elif x in (31, 37, 42):
            put(img, x, 8, PAL["steel"][5])
        else:
            put(img, x, 8, PAL["wood"][0] if x % 2 == 0 else PAL["steel"][1])

        # Lower wooden half: upper edge below split (y=9) + shaded underside (y=10)
        put(img, x, 9, PAL["wood"][5] if x < 35 else PAL["wood"][4])
        put(img, x, 10, PAL["wood"][3] if x < 37 else PAL["wood"][2])

    # Split-wood butt end outline at x=46 (leaving (46, 8) transparent for visible split notch)
    put(img, 46, 6, PAL["wood"][0])
    put(img, 46, 7, PAL["wood"][0])
    put(img, 46, 9, PAL["wood"][0])
    put(img, 46, 10, PAL["wood"][0])

    return img


def draw_lodge_wooden_flask_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the case base (y=28..29)
    for x in range(3, 29):
        put(img, x, 28, PAL["pavement"][0] if x in (3, 28) else PAL["ink"][0])
    for x in range(5, 27):
        put(img, x, 29, PAL["pavement"][0])

    # 2. Open russet leather case back rim, wooden inner liner & open dark compartment (y=2..16, x=2..29)
    for x in range(4, 28):
        put(img, x, 2, PAL["brick"][0])

    put(img, 3, 3, PAL["brick"][0])
    put(img, 28, 3, PAL["brick"][0])
    for x in range(4, 28):
        if x in (6, 11, 16, 21, 25):
            col = PAL["cream"][3]
        elif x < 13:
            col = PAL["brick"][5]
        elif x < 21:
            col = PAL["brick"][4]
        else:
            col = PAL["brick"][3]
        put(img, x, 3, col)

    # Wooden inner frame liner inside the open leather case
    put(img, 3, 4, PAL["brick"][0])
    put(img, 28, 4, PAL["brick"][0])
    for x in range(4, 28):
        col = PAL["wood"][5] if x < 12 else (PAL["wood"][4] if x < 20 else PAL["wood"][3])
        put(img, x, 4, col)

    # Open interior hollow & wooden compartment dividers
    for y in range(5, 17):
        put(img, 2, y, PAL["brick"][0] if y >= 6 else (0, 0, 0, 0))
        put(img, 29, y, PAL["brick"][0] if y >= 6 else (0, 0, 0, 0))
        put(img, 3, y, PAL["brick"][0] if y == 5 else (PAL["brick"][5] if y <= 10 else PAL["brick"][4]))
        put(img, 28, y, PAL["brick"][0] if y == 5 else (PAL["brick"][3] if y <= 10 else PAL["brick"][2]))

        for x in range(4, 28):
            if x in (11, 19) and y <= 10:
                put(img, x, y, PAL["wood"][3])
            elif x in (12, 20) and y <= 10:
                put(img, x, y, PAL["wood"][2])
            else:
                put(img, x, y, PAL["darkwood"][0])

    # 3. Three squat clay flasks sitting shoulder to shoulder (x0 = 4, 12, 20; width 8px each; y=5..16)
    for idx, x0 in enumerate((4, 12, 20)):
        # Squat clay neck & open 3/4 rim (y=5..8)
        put(img, x0 + 2, 5, PAL["cedar"][0])
        put(img, x0 + 3, 5, PAL["cedar"][4] if idx < 2 else PAL["cedar"][3])
        put(img, x0 + 4, 5, PAL["cedar"][4] if idx == 0 else PAL["cedar"][3])
        put(img, x0 + 5, 5, PAL["cedar"][0])

        # Open circular mouth at y=6
        put(img, x0 + 1, 6, PAL["cedar"][0])
        put(img, x0 + 2, 6, PAL["cedar"][5])
        put(img, x0 + 3, 6, PAL["ink"][0])
        put(img, x0 + 4, 6, PAL["ink"][0])
        put(img, x0 + 5, 6, PAL["cedar"][3])
        put(img, x0 + 6, 6, PAL["cedar"][0])

        # Front rolled clay lip at y=7
        put(img, x0 + 1, 7, PAL["cedar"][0])
        put(img, x0 + 2, 7, PAL["cream"][5] if idx < 2 else PAL["cedar"][6])
        put(img, x0 + 3, 7, PAL["cedar"][6])
        put(img, x0 + 4, 7, PAL["cedar"][5])
        put(img, x0 + 5, 7, PAL["cedar"][3])
        put(img, x0 + 6, 7, PAL["cedar"][0])

        # Short neck pinch at y=8
        put(img, x0 + 1, 8, PAL["cedar"][0])
        put(img, x0 + 2, 8, PAL["cedar"][4])
        put(img, x0 + 3, 8, PAL["cedar"][3])
        put(img, x0 + 4, 8, PAL["cedar"][2])
        put(img, x0 + 5, 8, PAL["cedar"][1])
        put(img, x0 + 6, 8, PAL["cedar"][0])

        # Upper rounded shoulder swell at y=9
        put(img, x0 + 1, 9, PAL["cedar"][0])
        put(img, x0 + 2, 9, PAL["cedar"][6])
        put(img, x0 + 3, 9, PAL["cedar"][6] if idx < 2 else PAL["cedar"][5])
        put(img, x0 + 4, 9, PAL["cedar"][5])
        put(img, x0 + 5, 9, PAL["cedar"][3])
        put(img, x0 + 6, 9, PAL["cedar"][0])

        # Full rounded clay shoulders touching shoulder to shoulder (y=10..16, dx=0..7)
        for y in range(10, 17):
            for dx in range(8):
                x = x0 + dx
                if dx == 7:
                    col = PAL["cedar"][0]
                elif dx == 0:
                    if idx == 0 or y == 10:
                        col = PAL["cedar"][0]
                    else:
                        col = PAL["cedar"][4] if y <= 12 else PAL["cedar"][3]
                else:
                    # 3D spherical top-left clay shading
                    if dx in (1, 2) and y in (10, 11):
                        col = PAL["cream"][5] if (dx == 2 and y == 10 and idx < 2) else PAL["cedar"][6]
                    elif dx in (1, 2, 3) and y <= 13:
                        col = PAL["cedar"][5]
                    elif dx in (1, 2) and y >= 14:
                        col = PAL["cedar"][4]
                    elif dx == 3 and y >= 14:
                        col = PAL["cedar"][4] if y == 14 else PAL["cedar"][3]
                    elif dx == 4:
                        col = PAL["cedar"][4] if y <= 12 else PAL["cedar"][3]
                    elif dx == 5:
                        col = PAL["cedar"][3] if y <= 11 else PAL["cedar"][2]
                    else:
                        col = PAL["cedar"][1]
                put(img, x, y, col)

    # 4. Scalloped front flap & lower russet leather case front (y=14..27, x=2..29)
    top_scallop = [14, 15, 15, 16, 16, 15, 15, 14]
    bot_scallop = [19, 20, 21, 22, 22, 21, 20, 19]

    for x in range(3, 29):
        if x in (3, 28):
            yt = 14
            yb = 19
            dx = -1
        else:
            dx = (x - 4) % 8
            yt = top_scallop[dx]
            yb = bot_scallop[dx]

        # Scalloped front flap (yt .. yb)
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                col = PAL["brick"][0]
            elif y == yt + 1:
                col = PAL["brick"][6] if x < 12 else (PAL["brick"][5] if x < 21 else PAL["brick"][4])
            elif dx == 3 and y == 20:
                # Small brass stud glint on each scallop lobe
                col = PAL["yellow"][5]
            elif dx == 4 and y == 20:
                col = PAL["yellow"][3]
            elif dx in (1, 6) and y == yb - 1:
                # Fine saddle-stitching dot along scalloped border
                col = PAL["cream"][3]
            else:
                # Rich russet leather flap shading
                shade_val = (x - 3) * 0.08 + (y - 15) * 0.25
                if shade_val < 1.0:
                    col = PAL["brick"][5]
                elif shade_val < 1.9:
                    col = PAL["brick"][4]
                elif shade_val < 2.8:
                    col = PAL["brick"][3]
                else:
                    col = PAL["brick"][2]
            put(img, x, y, col)

        # Lower russet leather case body underneath the scalloped front flap (yb+1 .. 27)
        for y in range(yb + 1, 28):
            if y == 27:
                col = PAL["brick"][0]
            elif x == 3:
                col = PAL["brick"][4] if y < 25 else PAL["brick"][3]
            elif x == 28:
                col = PAL["brick"][2] if y < 24 else PAL["brick"][1]
            elif y == yb + 1:
                # 1px drop shadow cast by the overlapping scalloped front flap
                col = PAL["brick"][1]
            elif y == 25 and x in (5, 7, 9, 13, 15, 17, 21, 23, 25):
                col = PAL["floorwood"][4] if x < 19 else PAL["brick"][4]
            elif y == 26:
                col = PAL["brick"][2] if x < 14 else PAL["brick"][1]
            else:
                col = PAL["brick"][4] if x < 11 else (PAL["brick"][3] if x < 20 else PAL["brick"][2])
            put(img, x, y, col)

    # Outer side outlines of lower case body (x=2 and x=29, y=14..26)
    for y in range(14, 27):
        put(img, 2, y, PAL["brick"][0])
        put(img, 29, y, PAL["brick"][0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stoneware-cider-jug", (32, 32), draw_stoneware_cider_jug()),
        ("fa-campfire-popcorn-basket", (48, 16), draw_campfire_popcorn_basket()),
        ("fa-lodge-wooden-flask-case", (32, 32), draw_lodge_wooden_flask_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()