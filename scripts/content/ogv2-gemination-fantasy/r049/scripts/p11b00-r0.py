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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite is completely transparent")


def draw_oasis_scoop_wheel_toy() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    soil = PAL["soil"]
    brick = PAL["brick"]
    glass = PAL["glass"]
    white = PAL["white"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    teal = PAL["teal"]
    yellow = PAL["yellow"]

    # 1. Ground contact shadow under the shallow clay basin
    for y in range(21, 31):
        for x in range(3, 30):
            dx = (x - 16.0) / 13.0
            dy = (y - 25.7) / 4.7
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                pset(img, x, y, ink[0] if d2 <= 0.78 else soil[0])

    # 2. Shallow oval terracotta clay basin in 3/4 top-down view
    for x in range(2, 30):
        nx = (x - 15.5) / 13.5
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            dy = 4.4 * arc
            top_y = round(22.5 - dy)
            lip_y = round(22.5 + dy)
            bot_y = round(22.5 + dy + 2.5 * arc)

            # Front curved terracotta exterior wall
            for y in range(lip_y + 1, bot_y + 1):
                if y == bot_y or x in (2, 29):
                    col = brick[0]
                else:
                    if x <= 8:
                        col = brick[5] if y == lip_y + 1 else brick[4]
                    elif x <= 15:
                        col = brick[4] if y == lip_y + 1 else brick[3]
                    elif x <= 22:
                        col = brick[3] if y == lip_y + 1 else brick[2]
                    else:
                        col = brick[1]
                pset(img, x, y, col)

            # Basin top rim plane
            for y in range(top_y, lip_y + 1):
                if y == top_y or x in (2, 29):
                    col = brick[0]
                elif y == lip_y:
                    if x <= 13:
                        col = brick[6]
                    elif x <= 20:
                        col = brick[5]
                    elif x <= 25:
                        col = brick[3]
                    else:
                        col = brick[2]
                else:
                    if x <= 14 and y <= 22:
                        col = brick[6] if (6 <= x <= 12 and y == top_y + 1) else brick[5]
                    elif x <= 21:
                        col = brick[4]
                    else:
                        col = brick[3]
                pset(img, x, y, col)

    # Inner basin cavity + clear oasis water surface
    for x in range(4, 28):
        nx = (x - 15.5) / 11.4
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            dy = 3.1 * arc
            in_top = round(22.6 - dy)
            in_bot = round(22.6 + dy)
            for y in range(in_top, in_bot + 1):
                if y == in_top:
                    # Shaded inner clay wall above waterline
                    if x < 12:
                        pset(img, x, y, brick[1])
                    elif x < 18:
                        pset(img, x, y, brick[2])
                    else:
                        pset(img, x, y, brick[3])
                else:
                    # Oasis water shading
                    wx = (x - 13.5) / 11.0
                    wy = (y - 22.2) / 3.0
                    wd = wx * wx + wy * wy
                    if y == in_top + 1 and x > 19:
                        col = glass[2]
                    elif wd < 0.35:
                        col = glass[5]
                    elif wd < 0.75:
                        col = glass[4]
                    else:
                        col = glass[3]
                    pset(img, x, y, col)

    # Gentle water surface highlights
    for sx, sy in [(9, 24), (10, 24), (11, 24), (20, 23), (21, 23), (22, 23)]:
        pset(img, sx, sy, glass[6])

    # 3. Back arm & submerged base bar of the low red wooden fork stand
    for bx in range(11, 22):
        pset(img, bx, 22, red[1] if bx > 16 else red[2])
    pset(img, 14, 22, glass[5])
    pset(img, 18, 22, glass[4])

    # Back fork post rising from (20, 21) behind wheel up to back axle (18, 10)
    for y in range(10, 22):
        t = (y - 10) / 11.0
        cx = round(18.0 + 2.0 * t)
        pset(img, cx - 1, y, red[2])
        pset(img, cx, y, red[1])
        pset(img, cx + 1, y, red[0])
    pset(img, 18, 9, red[0])
    pset(img, 20, 21, glass[5])

    # 4. Spoked wooden water wheel (center at (16, 11))
    # Back 3D thickness of wooden rim shifted (+1, 0)
    for y in range(3, 20):
        for x in range(9, 26):
            dist_b = math.hypot(x - 17.0, y - 10.7)
            if 5.3 <= dist_b <= 7.25:
                if dist_b >= 6.55:
                    pset(img, x, y, wood[0])
                else:
                    pset(img, x, y, wood[2] if (x + y) < 28 else wood[1])

    # 6 clean wooden spokes with open background gaps between them
    spokes = [
        # Up (90 deg)
        [(16, 6), (16, 7), (16, 8), (16, 9)],
        # Down (270 deg)
        [(16, 13), (16, 14), (16, 15), (16, 16)],
        # Up-Left (150 deg)
        [(11, 8), (12, 9), (13, 9), (14, 10)],
        # Up-Right (30 deg)
        [(21, 8), (20, 9), (19, 9), (18, 10)],
        # Down-Left (210 deg)
        [(11, 14), (12, 13), (13, 13), (14, 12)],
        # Down-Right (330 deg)
        [(21, 14), (20, 13), (19, 13), (18, 12)],
    ]
    for idx, sp in enumerate(spokes):
        for sx, sy in sp:
            # Slight 3D shadow pixel behind spoke without closing pie gaps
            if idx in (0, 1):
                pset(img, sx + 1, sy, wood[1])
            col = cedar[5] if (sx + sy) <= 25 else (cedar[3] if (sx + sy) <= 29 else wood[3])
            pset(img, sx, sy, col)

    # Front wooden wheel rim
    for y in range(3, 20):
        for x in range(8, 25):
            dist = math.hypot(x - 16.0, y - 11.0)
            if 5.15 <= dist <= 7.25:
                if dist >= 6.6:
                    pset(img, x, y, wood[0])
                elif dist <= 5.55:
                    pset(img, x, y, wood[1] if (x + y) < 27 else wood[0])
                else:
                    light = -((x - 16) + (y - 11))
                    if light >= 5:
                        col = cedar[5]
                    elif light >= 1:
                        col = cedar[4]
                    elif light >= -3:
                        col = cedar[3]
                    else:
                        col = wood[3]
                    pset(img, x, y, col)

    # Central wooden hub + brass axle pin
    for hy in range(10, 13):
        for hx in range(15, 18):
            if (hx, hy) in [(15, 10), (17, 10), (15, 12), (17, 12)]:
                pset(img, hx, hy, wood[0])
            elif (hx + hy) <= 26:
                pset(img, hx, hy, cedar[5])
            else:
                pset(img, hx, hy, wood[3])
    pset(img, 16, 11, yellow[5])

    # 5. Front post of the low red wooden fork stand (from axle down-left into basin)
    front_fork_rows = [
        (12, [(14, red[0]), (15, red[4]), (16, red[2]), (17, red[0])]),
        (13, [(14, red[0]), (15, red[5]), (16, red[3]), (17, red[0])]),
        (14, [(13, red[0]), (14, red[5]), (15, red[3]), (16, red[0])]),
        (15, [(13, red[0]), (14, red[4]), (15, red[2]), (16, red[0])]),
        (16, [(12, red[0]), (13, red[4]), (14, red[3]), (15, red[0])]),
        (17, [(12, red[0]), (13, red[4]), (14, red[2]), (15, red[0])]),
        (18, [(11, red[0]), (12, red[4]), (13, red[2]), (14, red[0])]),
        (19, [(11, red[0]), (12, red[3]), (13, red[2]), (14, red[0])]),
        (20, [(11, red[0]), (12, red[3]), (13, red[1]), (14, red[0])]),
        (21, [(10, red[0]), (11, red[3]), (12, red[2]), (13, red[0])]),
        (22, [(10, glass[6]), (11, red[2]), (12, red[1]), (13, glass[5])]),
    ]
    for ry, row_px in front_fork_rows:
        for rx, rcol in row_px:
            pset(img, rx, ry, rcol)

    # 6. Little 3D turquoise cup scoops around the rim
    # Cup 1: Top (12 o'clock) cresting & spilling water left
    cup_top = [
        (14, 1, glass[6]), (15, 1, teal[0]), (16, 1, teal[0]), (17, 1, teal[0]),
        (14, 2, white[6]), (15, 2, glass[6]), (16, 2, teal[5]), (17, 2, teal[4]), (18, 2, teal[0]),
        (14, 3, teal[0]), (15, 3, teal[4]), (16, 3, teal[3]), (17, 3, teal[2]), (18, 3, teal[0]),
        (15, 4, teal[0]), (16, 4, teal[0]), (17, 4, teal[0]),
    ]
    # Cup 2: Upper-Left (10 o'clock) rising full of water
    cup_ul = [
        (7, 4, teal[0]), (8, 4, teal[0]), (9, 4, teal[0]),
        (6, 5, teal[0]), (7, 5, white[6]), (8, 5, glass[6]), (9, 5, glass[4]), (10, 5, teal[0]),
        (6, 6, teal[0]), (7, 6, teal[5]), (8, 6, teal[4]), (9, 6, teal[3]), (10, 6, teal[0]),
        (6, 7, teal[0]), (7, 7, teal[4]), (8, 7, teal[3]), (9, 7, teal[2]), (10, 7, teal[0]),
        (7, 8, teal[0]), (8, 8, teal[0]), (9, 8, teal[0]),
    ]
    # Cup 3: Lower-Left (8 o'clock) freshly lifted, brimming with water
    cup_ll = [
        (7, 13, teal[0]), (8, 13, teal[0]), (9, 13, teal[0]),
        (6, 14, teal[0]), (7, 14, white[6]), (8, 14, glass[6]), (9, 14, glass[4]), (10, 14, teal[0]),
        (6, 15, teal[0]), (7, 15, teal[5]), (8, 15, teal[4]), (9, 15, teal[3]), (10, 15, teal[0]),
        (6, 16, teal[0]), (7, 16, teal[3]), (8, 16, teal[2]), (9, 16, teal[1]), (10, 16, teal[0]),
        (7, 17, teal[0]), (8, 17, teal[0]), (9, 17, teal[0]),
    ]
    # Cup 4: Bottom (6 o'clock) dipping right into the clay basin water with splash ripples
    cup_bot = [
        (15, 18, teal[0]), (16, 18, teal[0]), (17, 18, teal[0]),
        (14, 19, teal[0]), (15, 19, teal[4]), (16, 19, teal[3]), (17, 19, teal[1]), (18, 19, teal[0]),
        (14, 20, teal[0]), (15, 20, teal[3]), (16, 20, teal[2]), (17, 20, glass[4]), (18, 20, teal[0]),
        (13, 21, white[6]), (14, 21, glass[6]), (15, 21, teal[2]), (16, 21, glass[5]), (17, 21, glass[6]), (18, 21, white[6]),
        (14, 22, glass[5]), (15, 22, glass[6]), (16, 22, white[6]), (17, 22, glass[6]), (18, 22, glass[5]),
    ]
    # Cup 5: Lower-Right (4 o'clock) empty cup descending
    cup_lr = [
        (23, 13, teal[0]), (24, 13, teal[0]), (25, 13, teal[0]),
        (22, 14, teal[0]), (23, 14, teal[4]), (24, 14, teal[3]), (25, 14, teal[2]), (26, 14, teal[0]),
        (22, 15, teal[0]), (23, 15, teal[3]), (24, 15, teal[2]), (25, 15, teal[1]), (26, 15, teal[0]),
        (22, 16, teal[0]), (23, 16, teal[1]), (24, 16, teal[1]), (25, 16, teal[0]), (26, 16, teal[0]),
        (23, 17, teal[0]), (24, 17, teal[0]), (25, 17, teal[0]),
    ]
    # Cup 6: Upper-Right (2 o'clock) empty cup tipping downward
    cup_ur = [
        (23, 4, teal[0]), (24, 4, teal[0]), (25, 4, teal[0]),
        (22, 5, teal[0]), (23, 5, teal[5]), (24, 5, teal[4]), (25, 5, teal[3]), (26, 5, teal[0]),
        (22, 6, teal[0]), (23, 6, teal[3]), (24, 6, teal[2]), (25, 6, teal[1]), (26, 6, teal[0]),
        (22, 7, teal[0]), (23, 7, teal[2]), (24, 7, teal[1]), (25, 7, teal[0]),
        (23, 8, teal[0]), (24, 8, teal[0]),
    ]

    for group in (cup_top, cup_ul, cup_ll, cup_bot, cup_lr, cup_ur):
        for cx, cy, ccol in group:
            pset(img, cx, cy, ccol)

    # 7. Crisp falling water drops from the cups + splash ring on the basin water
    drops = [
        # Drop A spilling from top cup
        (12, 2, glass[1]), (13, 2, white[6]),
        (11, 3, glass[1]), (12, 3, glass[6]), (13, 3, glass[1]),
        (12, 4, glass[1]),
        # Drop B falling mid-air below upper-left cup
        (7, 9, glass[1]),
        (6, 10, glass[1]), (7, 10, white[6]), (8, 10, glass[5]), (9, 10, glass[1]),
        (7, 11, glass[1]), (8, 11, glass[1]),
        # Drop C falling below lower-left cup across clay rim into basin water
        (7, 18, glass[1]), (8, 18, glass[5]),
        (6, 19, glass[1]), (7, 19, white[6]), (8, 19, glass[6]), (9, 19, glass[1]),
        (7, 20, glass[4]), (8, 20, glass[1]),
        # Splash droplet & ripple ring inside left water surface
        (7, 22, white[6]), (8, 22, glass[6]),
        (6, 23, glass[6]), (7, 23, glass[3]), (8, 23, glass[3]), (9, 23, white[6]),
    ]
    for dx, dy, dcol in drops:
        pset(img, dx, dy, dcol)

    return img


def draw_caravan_fan_bellows() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # Column bounds for the upper fan-shaped wooden board (flat 3/4 top surface)
    # Narrow hinge neck on left (x=7..10), stepped/broad rounded fan belly (x=11..21),
    # curving inward at shoulder (x=21..22) into flat upper paddle handle (x=23..30).
    upper_spans = {
        7: (10, 13),
        8: (9, 13),
        9: (8, 13),
        10: (7, 14),
        11: (5, 14),
        12: (5, 14),
        13: (3, 14),
        14: (3, 14),
        15: (2, 14),
        16: (2, 14),
        17: (2, 14),
        18: (2, 14),
        19: (2, 13),
        20: (3, 13),
        21: (4, 12),
        22: (6, 11),
        23: (6, 10),
        24: (6, 10),
        25: (6, 10),
        26: (6, 10),
        27: (6, 10),
        28: (6, 10),
        29: (6, 10),
        30: (7, 9),
    }

    # Bottom board / leather lower boundary per column
    pleat_bot_map = {
        8: 16,
        9: 17,
        10: 19,
        11: 20,
        12: 21,
        13: 22,
        14: 23,
        15: 24,
        16: 24,
        17: 24,
        18: 24,
        19: 24,
        20: 23,
        21: 22,
    }

    # 1. Ground contact shadow under bottom wooden board, lower handle, and hinge
    for x in range(4, 23):
        b_y = pleat_bot_map.get(x, 16) + 2
        pset(img, x, b_y, ink[0])
        pset(img, x, b_y + 1, soil[0])
    for x in range(22, 30):
        pset(img, x, 25, ink[0] if x < 28 else soil[0])
        if x < 28:
            pset(img, x, 26, soil[0])
    for x in range(2, 7):
        pset(img, x, 16, soil[0])

    # 2. Bottom fan-shaped wooden board protruding rim & second separate lower handle
    # Lower rim under the pleats (x = 8..21)
    for x, pbot in pleat_bot_map.items():
        # Visible edge of bottom painted/wooden board
        pset(img, x, pbot + 1, blue[2] if (x in (14, 15, 18, 19)) else wood[3])
        pset(img, x, pbot + 2, wood[0])
    # Brass tacks on bottom board rim
    for tx in (12, 16, 20):
        pset(img, tx, pleat_bot_map[tx] + 1, yellow[4])

    # Separate lower wooden paddle handle (x = 21..29, y = 20..24), painted blue at base
    for x in range(21, 30):
        if x == 29:
            pset(img, x, 21, wood[0])
            pset(img, x, 22, wood[3])
            pset(img, x, 23, wood[0])
        else:
            pset(img, x, 20, navy[0] if x <= 24 else wood[0])
            # Flat 3/4 top surface of lower handle
            if x <= 23:
                pset(img, x, 21, blue[3])
                pset(img, x, 22, navy[2])
            elif x == 24:
                pset(img, x, 21, blue[2])
                pset(img, x, 22, wood[4])
            else:
                pset(img, x, 21, cedar[4])
                pset(img, x, 22, cedar[3])
            # Front thickness & bottom outline of lower handle
            pset(img, x, 23, wood[2])
            pset(img, x, 24, wood[0])
    # Hanging hole in lower wooden handle
    pset(img, 27, 22, wood[0])

    # 3. Three fanning ochre leather accordion pleats between top and bottom boards
    for x in range(8, 22):
        _, u_bot = upper_spans[x]
        ptop = u_bot + 2  # right below upper board's 1px thickness + 1px dark lip
        pbot = pleat_bot_map[x]
        h = pbot - ptop + 1
        if h <= 2:
            for y in range(ptop, pbot + 1):
                pset(img, x, y, orange[2] if y == ptop else orange[0])
            continue

        # Explicit fanning crease & ridge positions for 3 crisp pleats
        c1 = ptop + max(1, round((h - 1) * 0.34))
        c2 = ptop + max(c1 - ptop + 2, round((h - 1) * 0.68))
        c2 = min(c2, pbot - 1)

        for y in range(ptop, pbot + 1):
            if y in (c1, c2, pbot):
                col = orange[0] if x > 14 else yellow[0]
            elif y in (ptop, c1 + 1, c2 + 1):
                # Sunlit upper ridge of each of the 3 ochre pleats
                if x <= 17 and y != c2 + 1:
                    col = yellow[4]
                elif x <= 19:
                    col = orange[4]
                else:
                    col = yellow[3]
            else:
                # Mid-slope of each ochre pleat
                col = orange[3] if x <= 17 else orange[2]
            pset(img, x, y, col)

    # Zigzag 3-pleat accordion right profile at x = 21..22 (between the two handles!)
    zigzag_right = [
        # Fold 1 crest sticking out to x=22
        (22, 14, orange[0]), (21, 14, orange[4]),
        (22, 15, orange[3]), (23, 15, orange[0]),
        # Valley 1 indented at x=21
        (21, 16, orange[0]), (22, 16, (0, 0, 0, 0)),
        # Fold 2 crest sticking out to x=22
        (22, 17, orange[4]), (23, 17, orange[0]),
        (22, 18, orange[2]), (23, 18, orange[0]),
        # Valley 2 indented at x=21
        (21, 19, orange[0]), (22, 19, (0, 0, 0, 0)),
        # Fold 3 crest sticking out to x=22
        (22, 20, orange[3]), (23, 20, orange[0]),
        (21, 21, orange[2]), (22, 21, orange[0]),
    ]
    for zx, zy, zcol in zigzag_right:
        pset(img, zx, zy, zcol)

    # 4. Wooden hinge headstock + blunt brass nozzle projecting left
    # Hinge block (x = 6..7, y = 10..15)
    for hx in (6, 7):
        pset(img, hx, 10, wood[0])
        pset(img, hx, 11, cedar[4])
        pset(img, hx, 12, wood[4])
        pset(img, hx, 13, wood[3])
        pset(img, hx, 14, wood[2])
        pset(img, hx, 15, wood[0])

    # Raised brass flange collar at x = 5, y = 10..15
    brass_collar = [
        (5, 10, yellow[0]),
        (5, 11, yellow[5]),
        (5, 12, yellow[4]),
        (5, 13, yellow[3]),
        (5, 14, yellow[1]),
        (5, 15, yellow[0]),
    ]
    for bx, by, bcol in brass_collar:
        pset(img, bx, by, bcol)

    # Blunt cylindrical brass nozzle barrel (x = 1..4, y = 11..15)
    for nx in range(1, 5):
        pset(img, nx, 11, yellow[0])
        pset(img, nx, 12, yellow[5] if nx in (2, 3) else yellow[4])
        pset(img, nx, 13, wood[0] if nx == 1 else yellow[3])
        pset(img, nx, 14, yellow[1] if nx <= 2 else yellow[2])
        pset(img, nx, 15, yellow[0])

    # 5. Upper fan-shaped wooden board + painted blue caravan pattern + upper handle
    for x, (y0, y1) in upper_spans.items():
        # Front wooden thickness + dark bottom outline directly below top surface
        if x < 30:
            pset(img, x, y1 + 1, wood[3] if x <= 19 else wood[2])
            pset(img, x, y1 + 2, wood[0])

        for y in range(y0, y1 + 1):
            # Outer perimeter outline
            prev_span = upper_spans.get(x - 1)
            next_span = upper_spans.get(x + 1)
            is_top_edge = (y == y0) or (prev_span is None or y < prev_span[0]) or (next_span is None or y < next_span[0])
            is_bot_edge = (y == y1) or (prev_span is None or y > prev_span[1]) or (next_span is None or y > next_span[1])

            if x == 30:
                col = wood[0] if y in (y0, y1) else cedar[4]
                pset(img, x, y, col)
                continue

            if x >= 23:
                # Upper wooden paddle handle
                if y == y0 or y == y1:
                    col = navy[0] if (x <= 24 and y == y0) else wood[0]
                elif x <= 24:
                    # Painted indigo collar extending onto handle base
                    col = blue[3] if y == y0 + 1 else (blue[2] if y == y0 + 2 else navy[2])
                else:
                    if y == y0 + 1:
                        col = cedar[5]
                    elif y == y0 + 2:
                        col = cedar[4]
                    else:
                        col = wood[4]
                pset(img, x, y, col)
                continue

            # Fan board (x = 7..22)
            if is_top_edge:
                col = navy[0] if (11 <= x <= 20) else wood[0]
            elif is_bot_edge:
                col = wood[4] if x <= 17 else wood[3]
            elif y == y0 + 1 and x >= 9:
                # Warm wooden inner bevel framing the painted indigo top
                col = cedar[5] if x <= 17 else cedar[4]
            elif x <= 8:
                col = cedar[4] if y <= 11 else wood[4]
            else:
                # Stepped indigo painted interior field shaded from top-left
                s = x + y
                if s <= 19:
                    col = blue[2]
                elif s <= 23:
                    col = navy[3]
                elif s <= 27:
                    col = navy[2]
                else:
                    col = navy[1]
            pset(img, x, y, col)

    # Hanging hole in upper wooden handle
    pset(img, 28, 8, wood[0])

    # Brass upholstery tacks along upper wooden board's front rim
    for tx, ty in [(10, 15), (13, 15), (16, 15), (19, 14), (21, 13)]:
        pset(img, tx, ty, yellow[5])

    # Painted light-blue & cream caravan folk fan motif on the upper board
    pattern_pixels = [
        # Central geometric diamond rosette & horizontal spine
        (10, 10, blue[4]), (11, 9, blue[5]), (12, 9, blue[4]), (13, 9, blue[5]),
        (15, 7, blue[4]), (16, 7, blue[5]), (17, 7, blue[4]),
        (14, 8, blue[4]), (15, 8, blue[5]), (16, 8, cream[5]), (17, 8, blue[5]), (18, 8, blue[4]),
        (14, 9, blue[3]), (15, 9, blue[5]), (16, 9, blue[5]), (17, 9, blue[4]), (18, 9, blue[3]),
        (15, 10, blue[4]), (16, 10, blue[4]), (17, 10, blue[3]),
        # Upper radiating painted fan petal
        (12, 7, blue[4]), (13, 6, blue[5]), (14, 6, blue[4]),
        (15, 5, blue[5]), (16, 5, blue[5]), (17, 4, blue[4]), (18, 5, blue[4]),
        # Lower radiating painted fan petal
        (12, 11, blue[3]), (13, 11, blue[4]), (14, 12, blue[4]),
        (15, 12, blue[5]), (16, 12, blue[4]), (17, 12, blue[4]), (18, 11, blue[3]),
        # Scalloped decorative arc near wide right shoulder
        (19, 6, blue[5]), (20, 7, blue[4]), (20, 8, blue[5]),
        (20, 9, blue[4]), (20, 10, blue[5]), (19, 11, blue[4]),
    ]
    for px_x, px_y, px_col in pattern_pixels:
        pset(img, px_x, px_y, px_col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-oasis-scoop-wheel-toy": draw_oasis_scoop_wheel_toy(),
        "fa-caravan-fan-bellows": draw_caravan_fan_bellows(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()