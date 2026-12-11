import math
import os
import sys
from PIL import Image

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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hspan(px, w, h, x1, x2, y, color):
    if 0 <= y < h:
        xa = max(0, x1)
        xb = min(w - 1, x2)
        for x in range(xa, xb + 1):
            px[x, y] = color


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_ore_scoop_rocker():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows beneath the two wooden rockers
    hspan(px, w, h, 14, 21, 24, asphalt[1])
    hspan(px, w, h, 16, 19, 24, asphalt[0])

    hspan(px, w, h, 9, 23, 29, asphalt[1])
    hspan(px, w, h, 11, 21, 30, asphalt[1])
    hspan(px, w, h, 13, 19, 30, asphalt[0])

    # 2. Far curved oak rocker (3/4 background plane)
    for x in range(5, 30):
        yc = 22.4 - 0.032 * ((x - 18.0) ** 2)
        y0 = int(round(yc)) - 1
        top_col = wood[4] if x < 23 else wood[3]
        side_col = wood[2] if x < 24 else wood[1]
        put(px, w, h, x, y0, wood[0])
        put(px, w, h, x, y0 + 1, top_col)
        put(px, w, h, x, y0 + 2, side_col)
        put(px, w, h, x, y0 + 3, wood[0])

    # Far rocker scrolled tips
    for y in range(16, 20):
        put(px, w, h, 4, y, wood[0])
    put(px, w, h, 5, 15, wood[0])
    put(px, w, h, 6, 15, wood[0])
    put(px, w, h, 5, 16, wood[4])
    put(px, w, h, 6, 16, wood[3])

    for y in range(17, 21):
        put(px, w, h, 30, y, wood[0])
    put(px, w, h, 29, 16, wood[0])
    put(px, w, h, 30, 16, wood[0])
    put(px, w, h, 29, 17, wood[3])
    put(px, w, h, 29, 18, wood[2])

    # 3. 3/4 cross-stretchers connecting near rocker to far rocker + far legs
    for step in range(4):
        # Rear stretcher
        rx, ry = 7 + step, 24 - step
        put(px, w, h, rx - 1, ry, wood[0])
        put(px, w, h, rx, ry - 1, wood[0])
        put(px, w, h, rx, ry, wood[4])
        put(px, w, h, rx + 1, ry, wood[2])
        put(px, w, h, rx + 1, ry + 1, wood[0])
        # Front stretcher
        fx, fy = 23 + step, 24 - step
        put(px, w, h, fx - 1, fy, wood[0])
        put(px, w, h, fx, fy - 1, wood[0])
        put(px, w, h, fx, fy, wood[4])
        put(px, w, h, fx + 1, fy, wood[2])
        put(px, w, h, fx + 1, fy + 1, wood[0])

    # Far support posts under scoop
    for y in range(17, 22):
        put(px, w, h, 21, y, wood[0])
        put(px, w, h, 22, y, wood[3])
        put(px, w, h, 23, y, wood[2])
        put(px, w, h, 24, y, wood[0])

    # 4. Tall squared handle behind the backrest (3/4 U-handle with open window)
    # Top angled 3/4 crossbar from (2, 4) up-right to (9, 1)
    hspan(px, w, h, 6, 9, 1, kuro[0])
    hspan(px, w, h, 4, 5, 2, kuro[0])
    hspan(px, w, h, 6, 8, 2, steel[5])
    put(px, w, h, 9, 2, steel[4])
    put(px, w, h, 10, 2, kuro[0])

    hspan(px, w, h, 2, 3, 3, kuro[0])
    hspan(px, w, h, 4, 5, 3, steel[5])
    hspan(px, w, h, 6, 7, 3, steel[3])
    put(px, w, h, 8, 3, steel[4])
    put(px, w, h, 9, 3, steel[2])
    put(px, w, h, 10, 3, kuro[0])

    put(px, w, h, 1, 4, kuro[0])
    hspan(px, w, h, 2, 3, 4, steel[5])
    hspan(px, w, h, 4, 5, 4, steel[3])
    hspan(px, w, h, 6, 7, 4, kuro[0])
    put(px, w, h, 8, 4, steel[4])
    put(px, w, h, 9, 4, steel[2])
    put(px, w, h, 10, 4, kuro[0])

    # Near vertical handle post & lower rear mounting bracket
    for y in range(5, 10):
        put(px, w, h, 1, y, kuro[0])
        put(px, w, h, 2, y, steel[5] if y < 8 else steel[4])
        put(px, w, h, 3, y, steel[2])
        put(px, w, h, 4, y, kuro[0])

    put(px, w, h, 5, 5, kuro[0])
    put(px, w, h, 2, 10, kuro[0])
    hspan(px, w, h, 3, 6, 9, kuro[0])
    hspan(px, w, h, 3, 6, 10, steel[3])
    put(px, w, h, 3, 10, steel[4])
    hspan(px, w, h, 3, 6, 11, kuro[0])

    # 5. Big curved iron ore scoop forming bucket seat, backrest & low open front lip
    scoop_rows = {
        3: [(12, 15, kuro[0])],
        4: [(10, 11, kuro[0]), (12, 15, steel[5]), (16, 16, kuro[0])],
        5: [(8, 9, kuro[0]), (10, 12, steel[5]), (13, 15, kuro[1]), (16, 16, kuro[0])],
        6: [
            (7, 7, kuro[0]), (8, 9, steel[5]), (10, 12, kuro[1]),
            (13, 14, kuro[2]), (15, 15, steel[3]), (16, 16, kuro[0]),
        ],
        7: [
            (7, 7, kuro[0]), (8, 8, steel[4]), (9, 9, steel[5]),
            (10, 12, kuro[1]), (13, 14, kuro[2]), (15, 15, steel[3]), (16, 16, kuro[0]),
        ],
        8: [
            (6, 6, kuro[0]), (7, 7, steel[4]), (8, 8, steel[3]), (9, 9, steel[5]),
            (10, 12, kuro[1]), (13, 14, kuro[2]), (15, 15, steel[3]), (16, 16, kuro[0]),
        ],
        9: [
            (6, 6, kuro[0]), (7, 7, steel[4]), (8, 9, steel[3]), (10, 10, steel[5]),
            (11, 12, kuro[1]), (13, 15, kuro[2]), (16, 16, steel[3]), (17, 17, kuro[0]),
        ],
        10: [
            (6, 6, kuro[0]), (7, 7, steel[4]), (8, 8, steel[3]), (9, 9, kuro[4]),
            (10, 10, steel[5]), (11, 12, kuro[1]), (13, 15, kuro[3]),
            (16, 16, steel[4]), (17, 17, kuro[0]),
        ],
        11: [
            (6, 6, kuro[0]), (7, 7, steel[4]), (8, 8, steel[3]), (9, 10, kuro[4]),
            (11, 11, steel[5]), (12, 13, kuro[1]), (14, 16, kuro[3]),
            (17, 17, kuro[1]), (18, 18, steel[4]), (19, 19, kuro[0]),
        ],
        12: [
            (6, 6, kuro[0]), (7, 7, steel[4]), (8, 9, steel[3]), (10, 10, kuro[4]),
            (11, 11, steel[5]), (12, 13, kuro[1]), (14, 15, kuro[2]),
            (16, 16, kuro[1]), (17, 19, steel[3]), (20, 21, steel[4]), (22, 22, kuro[0]),
        ],
        13: [
            (6, 6, kuro[0]), (7, 7, steel[4]), (8, 9, steel[3]), (10, 11, kuro[4]),
            (12, 12, steel[5]), (13, 14, kuro[1]), (15, 15, kuro[1]),
            (16, 22, steel[3]), (23, 24, steel[4]), (25, 25, kuro[0]),
        ],
        14: [
            (7, 7, kuro[0]), (8, 8, steel[4]), (9, 11, steel[3]), (12, 12, kuro[4]),
            (13, 13, steel[5]), (14, 14, kuro[1]), (15, 19, kuro[4]),
            (20, 24, steel[4]), (25, 27, steel[5]), (28, 28, kuro[0]),
        ],
        15: [
            (7, 7, kuro[0]), (8, 9, steel[3]), (10, 12, kuro[4]), (13, 13, kuro[3]),
            (14, 15, steel[5]), (16, 18, kuro[2]), (19, 24, steel[4]),
            (25, 27, steel[5]), (28, 28, kuro[0]),
        ],
        16: [
            (8, 8, kuro[0]), (9, 10, steel[3]), (11, 15, kuro[4]),
            (16, 17, steel[5]), (18, 20, kuro[2]), (21, 24, steel[4]),
            (25, 26, steel[5]), (27, 27, kuro[0]),
        ],
        17: [
            (9, 9, kuro[0]), (10, 11, kuro[4]), (12, 17, kuro[3]),
            (18, 19, steel[5]), (20, 21, kuro[3]), (22, 24, steel[4]),
            (25, 25, steel[5]), (26, 26, kuro[0]),
        ],
        18: [
            (10, 10, kuro[0]), (11, 19, kuro[3]), (20, 22, steel[4]),
            (23, 24, steel[5]), (25, 25, kuro[0]),
        ],
        19: [(11, 11, kuro[0]), (12, 17, kuro[2]), (18, 23, kuro[3]), (24, 24, kuro[0])],
        20: [(12, 13, kuro[0]), (14, 22, kuro[2]), (23, 23, kuro[0])],
        21: [(14, 22, kuro[0])],
    }

    for y, spans in scoop_rows.items():
        for x1, x2, col in spans:
            hspan(px, w, h, x1, x2, y, col)

    # Small rivets along the curved iron ore scoop edge (bright head + crisp micro-shadow)
    rivets = [(8, 7), (8, 10), (9, 13), (11, 16), (14, 18), (18, 19), (22, 19)]
    for rx, ry in rivets:
        put(px, w, h, rx, ry, steel[6])
        put(px, w, h, rx, ry + 1, kuro[1])

    # 6. Near oak support legs cradling the iron scoop onto the near oak rocker
    for y in range(19, 26):
        off = -1 if y >= 22 else 0
        # Rear near leg
        lx = 9 + off
        if y == 19:
            hspan(px, w, h, lx, lx + 2, y, wood[0])
        else:
            put(px, w, h, lx, y, wood[0])
            put(px, w, h, lx + 1, y, wood[5])
            put(px, w, h, lx + 2, y, wood[3])
            put(px, w, h, lx + 3, y, wood[0])

    for y in range(20, 26):
        off = 1 if y >= 22 else 0
        # Front near leg
        fx = 20 + off
        if y == 20:
            hspan(px, w, h, fx, fx + 3, y, wood[0])
        else:
            put(px, w, h, fx, y, wood[0])
            put(px, w, h, fx + 1, y, wood[5])
            put(px, w, h, fx + 2, y, wood[3])
            put(px, w, h, fx + 3, y, wood[0])

    # 7. Near long curved oak rocker (foreground)
    for x in range(3, 30):
        yc = 27.6 - 0.034 * ((x - 16.0) ** 2)
        y0 = int(round(yc)) - 1
        if x < 14:
            top_col = wood[6]
            side_col = wood[4]
        elif x < 23:
            top_col = wood[5]
            side_col = wood[3]
        else:
            top_col = wood[4]
            side_col = wood[2]

        # Subtle oak grain variation
        if x in (9, 15, 21):
            side_col = wood[2] if x >= 15 else wood[3]

        # Structural leg mortise joints
        is_joint = (9 <= x <= 10) or (22 <= x <= 23)
        put(px, w, h, x, y0, wood[2] if is_joint else wood[0])
        put(px, w, h, x, y0 + 1, top_col)
        put(px, w, h, x, y0 + 2, side_col)
        put(px, w, h, x, y0 + 3, wood[0])

    # Near rocker scrolled wooden tips (left & right upturned ends)
    put(px, w, h, 2, 20, wood[0])
    put(px, w, h, 3, 19, wood[0])
    put(px, w, h, 4, 19, wood[0])
    put(px, w, h, 2, 21, wood[0])
    put(px, w, h, 2, 22, wood[0])
    put(px, w, h, 2, 23, wood[0])
    put(px, w, h, 3, 20, wood[6])
    put(px, w, h, 4, 20, wood[5])
    put(px, w, h, 3, 21, wood[5])
    put(px, w, h, 3, 22, wood[4])

    put(px, w, h, 30, 20, wood[0])
    put(px, w, h, 29, 19, wood[0])
    put(px, w, h, 28, 19, wood[0])
    put(px, w, h, 30, 21, wood[0])
    put(px, w, h, 30, 22, wood[0])
    put(px, w, h, 30, 23, wood[0])
    put(px, w, h, 29, 20, wood[4])
    put(px, w, h, 28, 20, wood[4])
    put(px, w, h, 29, 21, wood[3])
    put(px, w, h, 29, 22, wood[2])

    return img


def draw_copper_tier(px, w, h, cx, x_left, x_right, y_top_c, y_bot_c, ry_top, ry_bot, has_rolled_rim):
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    rx = (x_right - x_left) / 2.0

    for x in range(x_left, x_right + 1):
        nx = (x - cx) / rx
        rad = math.sqrt(max(0.0, 1.0 - nx * nx))
        yt_back = int(round(y_top_c - ry_top * rad))
        yt_front = int(round(y_top_c + ry_top * rad))
        yb_front = int(round(y_bot_c + ry_bot * rad))

        # 3/4 top elliptical disc / exposed graduated shoulder
        for y in range(yt_back, yt_front + 1):
            if x == x_left or x == x_right or y == yt_back:
                put(px, w, h, x, y, floorwood[0])
            else:
                if nx < -0.1:
                    c = orange[4]
                elif nx < 0.45:
                    c = orange[3]
                else:
                    c = orange[2]
                put(px, w, h, x, y, c)

        # Cylindrical copper front wall
        for y in range(yt_front, yb_front + 1):
            if x == x_left or x == x_right or y == yb_front:
                put(px, w, h, x, y, floorwood[0])
                continue

            if nx < -0.70:
                shade = 2
            elif nx < -0.46:
                shade = 4
            elif nx < -0.18:
                shade = 5
            elif nx < 0.16:
                shade = 3
            elif nx < 0.50:
                shade = 2
            elif nx < 0.78:
                shade = 1
            else:
                shade = 0

            # Bright rolled copper rim bead below tier seam
            if has_rolled_rim and y == yt_front + 1:
                shade = min(5, shade + 1)
            elif y == yb_front - 1:
                shade = max(0, shade - 1)

            put(px, w, h, x, y, orange[shade])


def draw_mushroom_lunch_carrier():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    soil = PAL["soil"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    cx = 15.5

    # 1. Opaque soft contact shadow beneath the bottom copper tier
    for y in range(27, 31):
        for x in range(5, 28):
            d = ((x - 16.0) / 10.5) ** 2 + ((y - 28.6) / 2.0) ** 2
            if d <= 0.55:
                put(px, w, h, x, y, asphalt[0])
            elif d <= 1.0:
                put(px, w, h, x, y, asphalt[1])

    # 2. Three stacked graduated copper tiers below (drawn bottom-to-top)
    # Tier 1 (bottom, widest: x=6..25)
    draw_copper_tier(px, w, h, cx, 6, 25, 22.0, 26.2, 2.2, 2.8, True)
    # Tier 2 (middle: x=7..24)
    draw_copper_tier(px, w, h, cx, 7, 24, 17.3, 21.8, 2.0, 2.2, True)
    # Tier 3 (upper copper tier: x=8..23)
    draw_copper_tier(px, w, h, cx, 8, 23, 12.2, 17.1, 1.8, 1.9, False)

    # 3. Lid shaped like a single brown mushroom cap (x=6..25, overhanging Tier 3)
    cap_bounds = {}
    for x in range(6, 26):
        dx = abs(x - cx)
        if dx <= 3.5:
            yt, yb = 5, 13
        elif dx <= 4.5:
            yt, yb = 6, 13
        elif dx <= 5.5:
            yt, yb = 6, 12
        elif dx <= 7.5:
            yt, yb = 7, 12
        elif dx <= 8.5:
            yt, yb = 8, 11
        else:
            yt, yb = 9, 11
        cap_bounds[x] = (yt, yb)

    # Cast overhang shadow of the mushroom cap onto the top copper tier
    for x in range(9, 23):
        _, yb = cap_bounds[x]
        shad_col = orange[0] if x < 18 else floorwood[0]
        put(px, w, h, x, yb + 1, shad_col)

    cap_pixels = {
        (x, y)
        for x, (yt, yb) in cap_bounds.items()
        for y in range(yt, yb + 1)
    }

    for (x, y) in cap_pixels:
        yt, yb = cap_bounds[x]
        is_outline = (
            (x - 1, y) not in cap_pixels
            or (x + 1, y) not in cap_pixels
            or (x, y - 1) not in cap_pixels
            or (x, y + 1) not in cap_pixels
        )
        if is_outline:
            put(px, w, h, x, y, soil[0])
        else:
            dist = math.hypot((x - 11.6) / 7.2, (y - 7.1) / 4.0)
            if y == yb - 1:
                # Plump tucked-under mushroom margin shading
                col = soil[2] if x < 16 else soil[1]
            elif dist < 0.40:
                col = soil[5]
            elif dist < 0.76:
                col = soil[4]
            elif dist < 1.15:
                col = soil[3]
            elif dist < 1.52:
                col = soil[2]
            else:
                col = soil[1]
            put(px, w, h, x, y, col)

    # 4. Thick squared carrying handle & vertical locking tier straps
    # Top horizontal squared bar (y=0..3, x=2..29) showing 3/4 top plane + front face
    hspan(px, w, h, 3, 28, 0, kuro[0])

    put(px, w, h, 2, 1, kuro[0])
    for x in range(3, 29):
        if x < 15:
            top_c = steel[6] if 5 <= x <= 12 else steel[5]
        elif x < 23:
            top_c = steel[5]
        else:
            top_c = steel[4]
        put(px, w, h, x, 1, top_c)
    put(px, w, h, 29, 1, kuro[0])

    put(px, w, h, 2, 2, kuro[0])
    for x in range(3, 29):
        front_c = steel[3] if x < 19 else steel[2]
        put(px, w, h, x, 2, front_c)
    put(px, w, h, 29, 2, kuro[0])

    hspan(px, w, h, 5, 26, 3, kuro[0])

    # Corner rivets on squared handle
    put(px, w, h, 4, 2, steel[6])
    put(px, w, h, 27, 2, steel[5])

    # Left vertical locking strap (x=2..5, y=3..26)
    for y in range(3, 26):
        put(px, w, h, 2, y, kuro[0])
        put(px, w, h, 3, y, steel[5] if y < 10 else steel[4])
        put(px, w, h, 4, y, steel[2])
        put(px, w, h, 5, y, kuro[0])
    hspan(px, w, h, 3, 5, 26, kuro[0])

    # Right vertical locking strap (x=26..29, y=3..26)
    for y in range(3, 26):
        put(px, w, h, 26, y, kuro[0])
        put(px, w, h, 27, y, steel[3])
        put(px, w, h, 28, y, steel[1])
        put(px, w, h, 29, y, kuro[0])
    hspan(px, w, h, 26, 28, 26, kuro[0])

    # Horizontal locking clasps gripping each of the 3 copper tiers
    # Tier 3 clasps
    hspan(px, w, h, 5, 8, 14, kuro[0])
    hspan(px, w, h, 5, 7, 15, steel[4])
    put(px, w, h, 8, 15, kuro[0])
    hspan(px, w, h, 5, 8, 16, kuro[0])

    hspan(px, w, h, 23, 26, 14, kuro[0])
    put(px, w, h, 23, 15, kuro[0])
    hspan(px, w, h, 24, 26, 15, steel[2])
    hspan(px, w, h, 23, 26, 16, kuro[0])

    # Tier 2 clasps
    hspan(px, w, h, 5, 7, 19, kuro[0])
    hspan(px, w, h, 5, 6, 20, steel[4])
    put(px, w, h, 7, 20, kuro[0])
    hspan(px, w, h, 5, 7, 21, kuro[0])

    hspan(px, w, h, 24, 26, 19, kuro[0])
    put(px, w, h, 24, 20, kuro[0])
    hspan(px, w, h, 25, 26, 20, steel[2])
    hspan(px, w, h, 24, 26, 21, kuro[0])

    # Tier 1 bottom locking brackets with copper rivets
    hspan(px, w, h, 5, 6, 23, kuro[0])
    put(px, w, h, 4, 24, steel[4])
    put(px, w, h, 5, 24, orange[5])
    put(px, w, h, 6, 24, kuro[0])
    put(px, w, h, 5, 25, steel[3])
    put(px, w, h, 6, 25, kuro[0])

    hspan(px, w, h, 25, 26, 23, kuro[0])
    put(px, w, h, 25, 24, kuro[0])
    put(px, w, h, 26, 24, orange[4])
    put(px, w, h, 27, 24, steel[2])
    put(px, w, h, 25, 25, kuro[0])
    put(px, w, h, 26, 25, steel[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-ore-scoop-rocker": draw_ore_scoop_rocker(),
        "fa-dwarven-mushroom-lunch-carrier": draw_mushroom_lunch_carrier(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()