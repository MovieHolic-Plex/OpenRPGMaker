import math
import os
import random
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_lid_sled():
    """32x32 3/4 top-down upside-down black iron pot lid sled with firewood, blanket roll, and rope tied to handle."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    blue = PAL["blue"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    straw = PAL["straw"]

    # 1. Ground contact shadow under sled belly
    for y in range(21, 28):
        for x in range(5, 29):
            if ((x - 16.5) / 11.8) ** 2 + ((y - 22.8) / 4.3) ** 2 <= 1.0:
                put(img, x, y, ink[0])

    # 2. Big round black iron pot lid turned upside down (sled basin + 3/4 curved underside belly)
    def in_rim_out(x, y):
        return ((x - 16.5) / 13.2) ** 2 + ((y - 15.0) / 7.2) ** 2 <= 1.0

    def in_inner_bowl(x, y):
        return ((x - 16.5) / 11.1) ** 2 + ((y - 15.0) / 5.3) ** 2 <= 1.0

    def in_lid(x, y):
        if in_rim_out(x, y):
            return True
        if y >= 15 and ((x - 16.5) / 12.9) ** 2 + ((y - 16.8) / 8.8) ** 2 <= 1.0:
            return True
        return False

    for y in range(7, 27):
        for x in range(3, 30):
            if not in_lid(x, y):
                continue
            is_outer_edge = (
                not in_lid(x - 1, y)
                or not in_lid(x + 1, y)
                or not in_lid(x, y - 1)
                or not in_lid(x, y + 1)
            )
            if is_outer_edge:
                put(img, x, y, kuro[0])
            elif in_inner_bowl(x, y):
                # Concave upside-down lid interior: shadow on upper-left wall, slightly lighter lower-right slope
                shade_val = (x - 16.5) * 0.08 + (y - 15.0) * 0.14
                if shade_val < -0.35:
                    put(img, x, y, kuro[1])
                elif shade_val < 0.55:
                    put(img, x, y, kuro[2])
                else:
                    put(img, x, y, kuro[3])
            elif in_rim_out(x, y):
                # Upturned iron rim lip
                if x <= 14 and y <= 14:
                    put(img, x, y, kuro[6] if (x + y) % 4 != 0 else kuro[5])
                elif x <= 17:
                    put(img, x, y, kuro[5])
                elif x <= 23:
                    put(img, x, y, kuro[4])
                else:
                    put(img, x, y, kuro[3])
            else:
                # 3/4 front curved underside of the lid sled
                if in_rim_out(x, y - 1):
                    # Crisp crease directly beneath upturned front rim lip
                    put(img, x, y, kuro[1])
                else:
                    if x <= 13:
                        if 8 <= x <= 12 and y in (23, 24):
                            put(img, x, y, kuro[5])
                        else:
                            put(img, x, y, kuro[4])
                    elif x <= 19:
                        put(img, x, y, kuro[3] if not is_outer_edge and in_lid(x, y + 2) else kuro[2])
                    else:
                        put(img, x, y, kuro[2] if in_lid(x, y + 2) else kuro[1])

    # Specular iron glints on back-left rim
    put(img, 6, 11, kuro[7])
    put(img, 7, 10, kuro[7])

    # 3. Cargo Item A: Rolled blue camp blanket in back-upper cavity of sled (x=7..25, y=3..12)
    def yc_blanket(x):
        return 7.3 + (x - 8.0) * (1.7 / 15.0)

    for x in range(7, 24):
        yc = yc_blanket(x)
        r = 3.2 if x == 7 else 3.6
        for y in range(3, 14):
            dy = y - yc
            if abs(dy) <= r:
                if x == 7:
                    if abs(dy) >= r - 0.9:
                        put(img, x, y, blue[0])
                    else:
                        put(img, x, y, blue[3] if dy > 0 else blue[4])
                else:
                    if abs(dy) >= r - 0.85:
                        put(img, x, y, blue[0])
                    elif dy < -1.3:
                        put(img, x, y, blue[5] if 9 <= x <= 16 and dy > -2.4 else blue[4])
                    elif dy < 0.3:
                        put(img, x, y, blue[3])
                    elif dy < 1.8:
                        put(img, x, y, blue[2])
                    else:
                        put(img, x, y, blue[1])

    # Two leather bedroll straps cinching the blanket roll
    for sx in (11, 17):
        yc = yc_blanket(sx)
        y_top_s = int(math.ceil(yc - 3.6))
        y_bot_s = int(math.floor(yc + 3.6))
        for y in range(y_top_s, y_bot_s + 1):
            if y == y_top_s or y == y_bot_s:
                put(img, sx, y, cha[0])
                put(img, sx + 1, y, cha[0])
            elif y <= yc - 1.0:
                put(img, sx, y, cha[5])
                put(img, sx + 1, y, cha[4])
            elif y <= yc + 1.2:
                put(img, sx, y, cha[4])
                put(img, sx + 1, y, cha[3])
            else:
                put(img, sx, y, cha[2])
                put(img, sx + 1, y, cha[1])
        # Tiny brass buckle glint on each bedroll strap
        put(img, sx, int(round(yc - 0.5)), yellow[4])

    # Rolled spiral cloth end of the blanket roll (x=21..25, y=6..12)
    spiral_end = {
        (22, 6): blue[0], (23, 6): blue[0], (24, 6): blue[0],
        (21, 7): blue[0], (22, 7): blue[4], (23, 7): blue[4], (24, 7): blue[3], (25, 7): blue[0],
        (21, 8): blue[0], (22, 8): blue[4], (23, 8): blue[0], (24, 8): blue[1], (25, 8): blue[0],
        (21, 9): blue[0], (22, 9): blue[3], (23, 9): blue[5], (24, 9): blue[3], (25, 9): blue[0],
        (21, 10): blue[0], (22, 10): blue[1], (23, 10): blue[0], (24, 10): blue[3], (25, 10): blue[0],
        (21, 11): blue[0], (22, 11): blue[2], (23, 11): blue[2], (24, 11): blue[2], (25, 11): blue[0],
        (22, 12): blue[0], (23, 12): blue[0], (24, 12): blue[0],
    }
    for (px_x, px_y), col in spiral_end.items():
        put(img, px_x, px_y, col)

    # 4. Cargo Item B: Small bundle of 3 firewood logs tied with twine (x=7..23, y=11..19)
    # Log 1 (back-lower left log)
    for x in range(8, 20):
        put(img, x, 13, wood[0])
        put(img, x, 14, wood[4])
        put(img, x, 15, wood[3])
        put(img, x, 16, wood[2])
        put(img, x, 17, wood[0])
    for y in range(14, 17):
        put(img, 7, y, wood[0])
        put(img, 10, y, wood[1])
        put(img, 20, y, wood[0])
    put(img, 8, 14, cream[5])
    put(img, 9, 14, cream[4])
    put(img, 8, 15, cream[4])
    put(img, 9, 15, cedar[3])
    put(img, 8, 16, cream[3])
    put(img, 9, 16, cream[3])

    # Log 2 (front-lower log)
    for x in range(11, 23):
        put(img, x, 15, wood[0])
        put(img, x, 16, wood[5] if x % 3 != 0 else wood[4])
        put(img, x, 17, wood[3] if x % 4 != 0 else wood[4])
        put(img, x, 18, wood[2] if x < 19 else wood[1])
        put(img, x, 19, wood[0])
    for y in range(16, 19):
        put(img, 10, y, wood[0])
        put(img, 14, y, wood[1])
        put(img, 23, y, wood[0])
    log2_face = {
        (11, 16): cream[5], (12, 16): cream[5], (13, 16): cream[4],
        (11, 17): cream[4], (12, 17): cedar[3], (13, 17): cream[4],
        (11, 18): cream[3], (12, 18): cream[3], (13, 18): cream[2],
    }
    for (px_x, px_y), col in log2_face.items():
        put(img, px_x, px_y, col)

    # Log 3 (top log resting on Logs 1 & 2)
    for x in range(10, 22):
        put(img, x, 11, wood[0])
        put(img, x, 12, cedar[4] if x in (14, 15, 18) else wood[5])
        put(img, x, 13, wood[4] if x % 3 != 0 else wood[3])
        put(img, x, 14, wood[2])
        put(img, x, 15, wood[0])
    for y in range(12, 15):
        put(img, 9, y, wood[0])
        put(img, 13, y, wood[1])
        put(img, 22, y, wood[0])
    log3_face = {
        (10, 12): cream[5], (11, 12): cream[5], (12, 12): cream[4],
        (10, 13): cream[4], (11, 13): cedar[3], (12, 13): cream[4],
        (10, 14): cream[3], (11, 14): cream[3], (12, 14): cream[2],
    }
    for (px_x, px_y), col in log3_face.items():
        put(img, px_x, px_y, col)

    # Hemp twine binding around the middle of the 3 firewood logs (x=16..17)
    twine_pixels = {
        (16, 11): straw[0], (17, 11): straw[0],
        (16, 12): straw[5], (17, 12): straw[3],
        (16, 13): straw[4], (17, 13): straw[2],
        (16, 14): straw[3], (17, 14): straw[1],
        (16, 15): straw[2], (17, 15): straw[0],
        (16, 16): straw[5], (17, 16): straw[3],
        (16, 17): straw[4], (17, 17): straw[2],
        (16, 18): straw[2], (17, 18): straw[1],
        (16, 19): straw[0], (17, 19): straw[0],
    }
    for (px_x, px_y), col in twine_pixels.items():
        put(img, px_x, px_y, col)

    # Re-assert front upturned iron lid rim lip so it visibly cradles the cargo inside
    for y in range(18, 23):
        for x in range(4, 29):
            if in_rim_out(x, y) and not in_inner_bowl(x, y):
                is_outer = not in_lid(x - 1, y) or not in_lid(x + 1, y)
                if is_outer:
                    put(img, x, y, kuro[0])
                elif x <= 14:
                    put(img, x, y, kuro[6] if x in (9, 10, 11) and y == 20 else kuro[5])
                elif x <= 21:
                    put(img, x, y, kuro[5] if x <= 17 else kuro[4])
                else:
                    put(img, x, y, kuro[3])
    put(img, 10, 20, kuro[7])

    # 5. Front-left iron lid handle + tied thick rope tow loop resting on the ground
    def in_rope_loop(x, y):
        d_out = ((x - 7.5) / 6.2) ** 2 + ((y - 25.5) / 4.2) ** 2
        d_in = ((x - 7.5) / 3.1) ** 2 + ((y - 25.8) / 1.75) ** 2
        return d_out <= 1.0 and d_in >= 1.0

    # Ground contact shadow directly under rope tow loop
    for y in range(24, 30):
        for x in range(1, 14):
            if in_rope_loop(x, y) and not in_rope_loop(x, y + 1) and y >= 26:
                put(img, x, y + 1, ink[0])

    # Draw braided rope tow loop on ground
    for y in range(21, 30):
        for x in range(1, 15):
            if not in_rope_loop(x, y):
                continue
            edge = (
                not in_rope_loop(x - 1, y)
                or not in_rope_loop(x + 1, y)
                or not in_rope_loop(x, y - 1)
                or not in_rope_loop(x, y + 1)
            )
            if edge:
                # Keep interior strand thickness bright where loop is 2px thick
                has_top = in_rope_loop(x, y - 1)
                has_left = in_rope_loop(x - 1, y)
                has_bot = in_rope_loop(x, y + 1)
                has_right = in_rope_loop(x + 1, y)
                if not has_bot or not has_right:
                    if not has_top and has_bot:
                        put(img, x, y, straw[0])
                    elif not has_bot:
                        put(img, x, y, straw[0])
                    elif not has_right and x >= 11:
                        put(img, x, y, straw[0])
                    else:
                        put(img, x, y, straw[3] if (x + y) % 2 == 0 else straw[2])
                elif not has_top or not has_left:
                    put(img, x, y, straw[0])
                else:
                    put(img, x, y, straw[4])
            else:
                twist = (x + y) % 3
                if twist == 0:
                    put(img, x, y, straw[5])
                elif twist == 1:
                    put(img, x, y, straw[4])
                else:
                    put(img, x, y, straw[3])

    # Refine rope strand body so full loop has crisp 1px dark border + continuous bright twisted core
    rope_core = [
        (3, 23, straw[4]), (2, 24, straw[5]), (2, 25, straw[3]), (2, 26, straw[4]),
        (3, 26, straw[2]), (3, 27, straw[5]), (4, 27, straw[3]), (4, 28, straw[4]),
        (5, 28, straw[5]), (6, 28, straw[3]), (7, 28, straw[5]), (8, 28, straw[4]),
        (9, 28, straw[3]), (10, 28, straw[5]), (11, 28, straw[3]), (11, 27, straw[4]),
        (12, 27, straw[3]), (12, 26, straw[4]), (12, 25, straw[2]), (11, 24, straw[4]),
        (10, 23, straw[5]), (9, 23, straw[3]), (8, 23, straw[4]), (7, 22, straw[5]),
        (6, 22, straw[3]), (3, 22, straw[5]),
    ]
    for rx, ry, rcol in rope_core:
        put(img, rx, ry, rcol)

    # Iron U-loop handle bolted to front-left rim of the upside-down pot lid
    handle_pixels = {
        (4, 16): kuro[0], (5, 16): kuro[0],
        (2, 17): kuro[0], (3, 17): kuro[0], (4, 17): kuro[6], (5, 17): kuro[7], (6, 17): kuro[4],
        (1, 18): kuro[0], (2, 18): kuro[6], (3, 18): kuro[5], (4, 18): kuro[1],
        (1, 19): kuro[0], (2, 19): kuro[5], (3, 19): kuro[1],
        (1, 20): kuro[0], (2, 20): kuro[4],
    }
    for (hx, hy), hcol in handle_pixels.items():
        put(img, hx, hy, hcol)

    # Bulky rope knot tied directly onto the iron handle
    knot_pixels = {
        (3, 19): straw[0], (4, 19): straw[0], (5, 19): straw[0],
        (2, 20): straw[0], (3, 20): straw[5], (4, 20): straw[4], (5, 20): straw[5], (6, 20): straw[0],
        (2, 21): straw[0], (3, 21): straw[4], (4, 21): straw[2], (5, 21): straw[4], (6, 21): straw[3], (7, 21): straw[0],
        (2, 22): straw[0], (3, 22): straw[5], (4, 22): straw[3], (5, 22): straw[0],
    }
    for (kx, ky), kcol in knot_pixels.items():
        put(img, kx, ky, kcol)

    return img


def draw_frying_pan_case():
    """32x32 3/4 top-down fan-shaped brown leather case lying flat with long black frying pan handle and buckle strap."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]

    # Compute exact per-column top-plane bounds and 3/4 front wall bounds for the fan-shaped leather case (x=1..21)
    top_bounds = {}
    wall_bot = {}
    for x in range(1, 22):
        if x <= 9:
            val = 1.0 - ((x - 9.2) / 8.3) ** 2
            if val < 0:
                continue
            half_h = 9.2 * math.sqrt(val)
            y0 = int(round(13.0 - half_h))
            y1 = int(round(13.0 + half_h))
        else:
            step = (x - 10) // 2 + 1
            y0 = 4 + step
            y1 = 22 - step
        top_bounds[x] = (y0, y1)
        if x == 1:
            depth = 1
        elif x == 2:
            depth = 2
        elif x <= 18:
            depth = 4
        else:
            depth = 3
        wall_bot[x] = y1 + depth

    def in_case(x, y):
        return x in top_bounds and top_bounds[x][0] <= y <= wall_bot[x]

    # 1. Ground contact shadow under leather case & protruding frying pan handle
    for x in range(3, 22):
        put(img, x, wall_bot[x] + 1, ink[0])
    for x in range(22, 26):
        put(img, x, 17, ink[0])
    for x in range(26, 30):
        put(img, x, 18, ink[0])

    # 2. Fan-shaped brown leather case (top plane + 3/4 front gusset wall + saddle stitching)
    for x, (y0, y1) in top_bounds.items():
        wb = wall_bot[x]
        for y in range(y0, wb + 1):
            is_outline = (
                not in_case(x - 1, y)
                or not in_case(x + 1, y)
                or not in_case(x, y - 1)
                or not in_case(x, y + 1)
            )
            if is_outline:
                put(img, x, y, cha[0])
            elif y > y1:
                # 3/4 front vertical leather wall showing case thickness
                if x <= 9:
                    put(img, x, y, cha[3] if y == y1 + 1 else cha[2])
                else:
                    put(img, x, y, cha[2] if y == y1 + 1 else cha[1])
            elif y == y1:
                # Front ridge bevel separating top plane from front vertical wall
                put(img, x, y, cha[5] if x <= 11 else cha[4])
            else:
                # Top leather plane with subtle domed volume of the skillet inside
                d_dome = math.hypot((x - 7.5) / 5.2, (y - 11.2) / 5.2)
                if d_dome < 0.52:
                    col = cha[6]
                elif d_dome < 1.02:
                    col = cha[5]
                elif x >= 16 or y >= y1 - 2:
                    col = cha[3]
                else:
                    col = cha[4]

                # Perimeter saddle-stitching welt 1px inside top plane border
                near_top_border = (y == y0 + 1)
                near_bot_border = (y == y1 - 1 and x >= 5)
                near_left_border = (x <= 4 and (not in_case(x - 2, y) or y in (y0 + 2, y1 - 1)))
                if near_top_border or near_bot_border or near_left_border:
                    if (x + y) % 2 == 0:
                        col = cha[7] if (y <= 13 and x <= 14) else cha[6]
                    else:
                        col = cha[3] if y <= 13 else cha[2]
                put(img, x, y, col)

    # Dark collar throat at narrow end (x=20..21) where skillet handle exits
    for y in range(11, 17):
        put(img, 20, y, cha[1] if y in (11, 16) else cha[2])
        put(img, 21, y, cha[0] if y in (11, 16) else cha[1])

    # 3. Buckle strap wrapping across the fan-shaped leather case (x=13..16)
    # 1px contact shadow just right of the strap (x=17)
    for y in range(top_bounds[17][0] + 1, wall_bot[17]):
        if y <= top_bounds[17][1]:
            put(img, 17, y, cha[2])
        else:
            put(img, 17, y, cha[1])

    for sx in range(13, 17):
        sy0, sy1 = top_bounds[sx]
        swb = wall_bot[sx]
        for y in range(sy0, swb + 1):
            if y == sy0 or y == swb or sx in (13, 16):
                put(img, sx, y, wood[0])
            elif y > sy1:
                put(img, sx, y, wood[2] if sx == 14 else wood[1])
            else:
                put(img, sx, y, wood[5] if (sx == 14 and y <= 13) else (wood[4] if sx == 14 else wood[3]))

    # Strap punch holes above and below buckle
    put(img, 14, 8, wood[0])
    put(img, 15, 18, wood[0])

    # Brass buckle centered on the strap (x=12..17, y=10..16)
    buckle_pixels = {
        (13, 10): yellow[0], (14, 10): yellow[0], (15, 10): yellow[0], (16, 10): yellow[0],
        (12, 11): yellow[0], (13, 11): yellow[5], (14, 11): yellow[5], (15, 11): yellow[4], (16, 11): yellow[3], (17, 11): yellow[0],
        (12, 12): yellow[0], (13, 12): yellow[4], (14, 12): wood[1],   (15, 12): wood[2],   (16, 12): yellow[3], (17, 12): yellow[0],
        (12, 13): yellow[0], (13, 13): yellow[5], (14, 13): yellow[5], (15, 13): yellow[4], (16, 13): yellow[3], (17, 13): yellow[0],
        (12, 14): yellow[0], (13, 14): yellow[4], (14, 14): wood[1],   (15, 14): wood[2],   (16, 14): yellow[2], (17, 14): yellow[0],
        (12, 15): yellow[0], (13, 15): yellow[3], (14, 15): yellow[3], (15, 15): yellow[2], (16, 15): yellow[1], (17, 15): yellow[0],
        (13, 16): yellow[0], (14, 16): yellow[0], (15, 16): yellow[0], (16, 16): yellow[0],
    }
    for (bx, by), bcol in buckle_pixels.items():
        put(img, bx, by, bcol)

    # 4. Frying pan's long black cast-iron handle sticking out of the narrow end (x=20..30)
    # Base tucked inside narrow leather collar at x=20
    put(img, 20, 12, kuro[2])
    put(img, 20, 13, kuro[3])
    put(img, 20, 14, kuro[2])
    put(img, 20, 15, kuro[1])

    # Narrow handle shaft (x=21..25)
    for x in range(21, 26):
        put(img, x, 11, kuro[0])
        put(img, x, 12, kuro[3] if x == 21 else kuro[5])
        put(img, x, 13, kuro[4])
        put(img, x, 14, kuro[3])
        put(img, x, 15, kuro[1])
        put(img, x, 16, kuro[0])

    # Classic skillet handle teardrop flare (x=26..30) with hanging eyelet hole
    for x in range(26, 30):
        put(img, x, 10, kuro[0])
        put(img, x, 11, kuro[6] if x in (27, 28) else kuro[5])
        put(img, x, 12, kuro[4])
        put(img, x, 13, kuro[3])
        put(img, x, 14, kuro[3])
        put(img, x, 15, kuro[2])
        put(img, x, 16, kuro[1])
        put(img, x, 17, kuro[0])

    for y in range(11, 17):
        put(img, 30, y, kuro[0])

    # Hanging hole punched near the end of the frying pan handle
    put(img, 27, 12, kuro[0])
    put(img, 28, 12, kuro[0])
    put(img, 27, 13, TRANSPARENT)
    put(img, 28, 13, TRANSPARENT)
    put(img, 27, 14, kuro[5])
    put(img, 28, 14, kuro[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-lid-sled": draw_lid_sled(),
        "fa-camp-frying-pan-case": draw_frying_pan_case(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()