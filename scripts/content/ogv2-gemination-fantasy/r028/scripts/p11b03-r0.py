import math
import os
import sys
from PIL import Image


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
    return (
        int(hex_str[1:3], 16),
        int(hex_str[3:5], 16),
        int(hex_str[5:7], 16),
        255,
    )


C = {
    ramp: [hex_to_rgba(h) for h in shades]
    for ramp, shades in PALETTE.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in C.values()
    for rgba in shades
}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def vline(px, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(px, x, y, color)


def rect_fill(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, x, y, color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_helm_wheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = C["wood"]
    cedar = C["cedar"]
    darkwood = C["darkwood"]
    yellow = C["yellow"]
    kuro = C["kuro"]
    asphalt = C["asphalt"]

    cx, cy = 15, 14

    # 1. Soft opaque ground contact shadow under pedestal base
    hline(px, 7, 24, 30, asphalt[0])
    put(px, 7, 30, asphalt[1])
    put(px, 8, 30, asphalt[1])
    put(px, 23, 30, asphalt[1])
    put(px, 24, 30, asphalt[1])
    put(px, 25, 30, asphalt[2])
    put(px, 24, 29, asphalt[1])
    put(px, 25, 29, asphalt[2])

    # 2. Wide 3/4 top-down oak pedestal deck base (y=23..29, x=6..24)
    hline(px, 7, 23, 23, wood[0])
    for y in range(24, 29):
        put(px, 6, y, wood[0])
        put(px, 24, y, wood[0])
    hline(px, 7, 23, 29, wood[0])

    # Pedestal top plane (y=24..26) lit from top-left
    hline(px, 7, 13, 24, cedar[5])
    hline(px, 14, 20, 24, wood[6])
    hline(px, 21, 23, 24, wood[5])

    hline(px, 7, 15, 25, wood[6])
    hline(px, 16, 23, 25, wood[5])
    put(px, 9, 25, wood[4])
    put(px, 20, 25, wood[4])

    # Front bevel of top plane
    hline(px, 7, 14, 26, cedar[5])
    hline(px, 15, 20, 26, wood[6])
    hline(px, 21, 23, 26, wood[4])

    # Pedestal vertical front face (y=27..28)
    hline(px, 7, 14, 27, wood[3])
    hline(px, 15, 21, 27, wood[2])
    hline(px, 22, 23, 27, wood[1])

    hline(px, 7, 12, 28, wood[2])
    hline(px, 13, 23, 28, wood[1])
    # Brass corner rivets on pedestal front
    put(px, 8, 27, yellow[3])
    put(px, 22, 27, yellow[2])

    # 3. Upright wooden helm post rising from pedestal behind wheel axle (x=13..17, y=10..25)
    hline(px, 13, 17, 10, darkwood[0])
    put(px, 13, 11, darkwood[0])
    put(px, 14, 11, wood[6])
    put(px, 15, 11, wood[5])
    put(px, 16, 11, wood[4])
    put(px, 17, 11, darkwood[0])

    for y in range(12, 26):
        put(px, 13, y, darkwood[0])
        put(px, 14, y, darkwood[5])
        put(px, 15, y, darkwood[4])
        put(px, 16, y, darkwood[3])
        put(px, 17, y, darkwood[0])
    hline(px, 13, 17, 25, darkwood[1])

    # 4. Two tar-black chocks flanking the post & lower wheel on the deck (kuro ramp)
    # Left chock (x=9..12, y=21..25)
    put(px, 11, 21, kuro[0])
    put(px, 12, 21, kuro[0])
    put(px, 9, 22, kuro[0])
    put(px, 10, 22, kuro[0])
    put(px, 11, 22, kuro[5])
    put(px, 12, 22, kuro[4])
    put(px, 9, 23, kuro[0])
    put(px, 10, 23, kuro[4])
    put(px, 11, 23, kuro[3])
    put(px, 12, 23, kuro[2])
    put(px, 9, 24, kuro[0])
    put(px, 10, 24, kuro[3])
    put(px, 11, 24, kuro[2])
    put(px, 12, 24, kuro[1])
    hline(px, 9, 12, 25, kuro[0])

    # Right chock (x=18..21, y=21..25)
    put(px, 18, 21, kuro[0])
    put(px, 19, 21, kuro[0])
    put(px, 18, 22, kuro[4])
    put(px, 19, 22, kuro[3])
    put(px, 20, 22, kuro[0])
    put(px, 21, 22, kuro[0])
    put(px, 18, 23, kuro[3])
    put(px, 19, 23, kuro[2])
    put(px, 20, 23, kuro[1])
    put(px, 21, 23, kuro[0])
    put(px, 18, 24, kuro[2])
    put(px, 19, 24, kuro[1])
    put(px, 20, 24, kuro[1])
    put(px, 21, 24, kuro[0])
    hline(px, 18, 21, 25, kuro[0])

    # 5. Eight spokes (N, S, W, E, NW, NE, SW, SE) with clear transparent gaps
    # Outlines first inside inner circle (4 < r^2 <= 46)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            r2 = dx * dx + dy * dy
            if 4 < r2 <= 46:
                x, y = cx + dx, cy + dy
                # N spoke outline
                if dy <= -2 and abs(dx) == 1:
                    put(px, x, y, wood[0])
                # W and E spoke outlines
                elif abs(dx) >= 2 and abs(dy) == 1:
                    put(px, x, y, wood[0])
                # NW and SE diagonal spoke outlines
                elif dx * dy > 0 and abs(dx - dy) == 1:
                    put(px, x, y, wood[0])
                # NE and SW diagonal spoke outlines
                elif dx * dy < 0 and abs(dx + dy) == 1:
                    put(px, x, y, wood[0])

    # Lit turned spoke cores + brass ferrules near inner rim
    # N spoke
    for dy, col in [(-6, yellow[4]), (-5, wood[6]), (-4, cedar[5]), (-3, wood[5]), (-2, wood[4])]:
        put(px, cx, cy + dy, col)
    # S spoke (passes cleanly in front of darker post)
    for dy, col in [(2, wood[4]), (3, wood[5]), (4, wood[6]), (5, wood[5]), (6, yellow[3])]:
        put(px, cx - 1, cy + dy, wood[2])
        put(px, cx, cy + dy, col)
        put(px, cx + 1, cy + dy, wood[1])
    # W spoke
    for dx, col in [(-6, yellow[4]), (-5, wood[6]), (-4, cedar[5]), (-3, wood[5]), (-2, wood[4])]:
        put(px, cx + dx, cy, col)
    # E spoke
    for dx, col in [(2, wood[4]), (3, wood[5]), (4, wood[5]), (5, wood[4]), (6, yellow[3])]:
        put(px, cx + dx, cy, col)
    # NW spoke
    for k, col in [(-5, yellow[4]), (-4, cedar[5]), (-3, wood[6]), (-2, wood[5])]:
        put(px, cx + k, cy + k, col)
    # SE spoke
    for k, col in [(2, wood[4]), (3, wood[4]), (4, wood[3]), (5, yellow[2])]:
        put(px, cx + k, cy + k, col)
    # NE spoke
    for k, col in [(2, wood[5]), (3, wood[5]), (4, wood[4]), (5, yellow[3])]:
        put(px, cx + k, cy - k, col)
    # SW spoke
    for k, col in [(-5, yellow[3]), (-4, wood[5]), (-3, wood[5]), (-2, wood[4])]:
        put(px, cx + k, cy - k, col)

    # 6. Round oak rim with 3/4 top-plane thickness (shifted 1px up on upper back edge)
    for y in range(2, 26):
        for x in range(4, 27):
            dx = x - cx
            dy_front = y - cy
            dy_back = y - (cy - 1)
            r2_front = dx * dx + dy_front * dy_front
            r2_back = dx * dx + dy_back * dy_back

            in_front = 44 < r2_front <= 104
            in_back = (y <= cy) and (48 < r2_back <= 104)

            if in_back and not in_front:
                put(px, x, y, wood[0])
            elif in_front:
                # Check if inner or outer rim boundary on front ring
                is_outer_edge = False
                is_inner_edge = False
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr2_f = (dx + ndx) ** 2 + (dy_front + ndy) ** 2
                    nr2_b = (dx + ndx) ** 2 + (dy_back + ndy) ** 2
                    n_in_back = ((y + ndy) <= cy) and (48 < nr2_b <= 104)
                    if nr2_f > 104 and not n_in_back:
                        is_outer_edge = True
                    if nr2_f <= 44:
                        is_inner_edge = True

                if is_outer_edge or is_inner_edge:
                    # Top arch sits below the 1px back-edge outline, so its upper row is the lit top plane
                    if is_outer_edge and dy_front <= -7 and in_back:
                        put(px, x, y, cedar[5] if dx <= 2 else wood[6])
                    elif is_inner_edge and dy_front >= 6:
                        # Visible top inner thickness of lower rim in 3/4 view
                        put(px, x, y, wood[0])
                    else:
                        put(px, x, y, wood[0])
                else:
                    # Rich directional oak shading across the circular rim
                    score = -dx - 1.4 * dy_front
                    if dy_front <= -7:
                        col = cedar[5] if dx <= 1 else wood[6]
                    elif dy_front >= 6 and r2_front <= 68:
                        col = wood[5] if dx <= 0 else wood[4]
                    elif score > 6:
                        col = cedar[5]
                    elif score > 1:
                        col = wood[6]
                    elif score > -5:
                        col = wood[5]
                    elif score > -11:
                        col = wood[4]
                    else:
                        col = wood[3]
                    put(px, x, y, col)

    # Restore dark inner outline on very top inner arch where back rim met inner hole
    for dx in range(-4, 5):
        for y in range(cy - 8, cy - 5):
            r2_f = dx * dx + (y - cy) ** 2
            if 44 < r2_f <= 56:
                if (dx * dx + (y + 1 - cy) ** 2) <= 44:
                    put(px, cx + dx, y, wood[0])

    # Subtle brass rim joint pins at the 8 spoke stations on the wooden rim
    for pdx, pdy, bcol in [
        (0, -8, yellow[4]),
        (0, 8, yellow[2]),
        (-8, 0, yellow[4]),
        (8, 0, yellow[3]),
        (-6, -6, yellow[4]),
        (6, -6, yellow[3]),
        (-6, 6, yellow[3]),
        (6, 6, yellow[2]),
    ]:
        put(px, cx + pdx, cy + pdy, bcol)

    # 7. Eight turned handle pegs around the rim (N, S, W, E, NW, NE, SW, SE)
    # N handle peg (y=0..2)
    put(px, cx - 1, 2, wood[0])
    put(px, cx, 2, yellow[4])
    put(px, cx + 1, 2, wood[0])
    put(px, cx - 2, 1, wood[0])
    put(px, cx - 1, 1, cedar[5])
    put(px, cx, 1, wood[6])
    put(px, cx + 1, 1, wood[3])
    put(px, cx + 2, 1, wood[0])
    hline(px, cx - 1, cx + 1, 0, wood[0])

    # S handle peg (y=25..27, clearly visible in front of pedestal)
    put(px, cx - 1, 25, wood[0])
    put(px, cx, 25, yellow[3])
    put(px, cx + 1, 25, wood[0])
    put(px, cx - 2, 26, wood[0])
    put(px, cx - 1, 26, wood[5])
    put(px, cx, 26, wood[4])
    put(px, cx + 1, 26, wood[2])
    put(px, cx + 2, 26, wood[0])
    hline(px, cx - 1, cx + 1, 27, wood[0])

    # W handle peg (x=2..4)
    put(px, 4, cy - 1, wood[0])
    put(px, 4, cy, yellow[4])
    put(px, 4, cy + 1, wood[0])
    put(px, 3, cy - 2, wood[0])
    put(px, 3, cy - 1, cedar[5])
    put(px, 3, cy, wood[6])
    put(px, 3, cy + 1, wood[3])
    put(px, 3, cy + 2, wood[0])
    vline(px, 2, cy - 1, cy + 1, wood[0])

    # E handle peg (x=26..28)
    put(px, 26, cy - 1, wood[0])
    put(px, 26, cy, yellow[3])
    put(px, 26, cy + 1, wood[0])
    put(px, 27, cy - 2, wood[0])
    put(px, 27, cy - 1, wood[6])
    put(px, 27, cy, wood[4])
    put(px, 27, cy + 1, wood[2])
    put(px, 27, cy + 2, wood[0])
    vline(px, 28, cy - 1, cy + 1, wood[0])

    # NW diagonal peg (around (7,6) -> (5,4))
    for ox, oy in [(7, 5), (6, 7), (7, 4), (6, 4), (5, 4), (5, 5), (5, 6), (6, 8), (8, 5)]:
        put(px, ox, oy, wood[0])
    put(px, 7, 6, yellow[4])
    put(px, 6, 5, cedar[5])
    put(px, 7, 5, cedar[5])
    put(px, 6, 6, wood[5])
    put(px, 8, 4, wood[0])

    # NE diagonal peg (around (23,6) -> (25,4))
    for ox, oy in [(23, 5), (24, 7), (23, 4), (24, 4), (25, 4), (25, 5), (25, 6), (24, 8), (22, 4)]:
        put(px, ox, oy, wood[0])
    put(px, 23, 6, yellow[3])
    put(px, 23, 5, wood[6])
    put(px, 24, 5, wood[5])
    put(px, 24, 6, wood[3])

    # SW diagonal peg (around (7,22) -> (5,24))
    for ox, oy in [(6, 21), (8, 23), (5, 22), (5, 23), (5, 24), (6, 24), (7, 24), (6, 20), (8, 24)]:
        put(px, ox, oy, wood[0])
    put(px, 7, 22, yellow[3])
    put(px, 6, 22, wood[6])
    put(px, 6, 23, wood[5])
    put(px, 7, 23, wood[3])

    # SE diagonal peg (around (23,22) -> (25,24))
    for ox, oy in [(24, 21), (22, 23), (25, 22), (25, 23), (25, 24), (24, 24), (23, 24), (24, 20), (22, 24)]:
        put(px, ox, oy, wood[0])
    put(px, 23, 22, yellow[2])
    put(px, 24, 22, wood[4])
    put(px, 24, 23, wood[3])
    put(px, 23, 23, wood[2])

    # 8. 3D Brass Hub in the center (x=13..17, y=11..16)
    hline(px, cx - 1, cx + 1, cy - 3, yellow[0])
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                put(px, cx + dx, cy + dy, yellow[0])

    # Lit top brass barrel plane (y = cy - 2)
    put(px, cx - 1, cy - 2, yellow[5])
    put(px, cx, cy - 2, yellow[4])
    put(px, cx + 1, cy - 2, yellow[3])

    # Front circular brass face (3x3 core inside dark brass ring)
    put(px, cx - 1, cy - 1, yellow[5])
    put(px, cx, cy - 1, yellow[4])
    put(px, cx + 1, cy - 1, yellow[3])

    put(px, cx - 1, cy, yellow[4])
    put(px, cx, cy, yellow[1])  # Center axle pin
    put(px, cx + 1, cy, yellow[2])

    put(px, cx - 1, cy + 1, yellow[3])
    put(px, cx, cy + 1, yellow[2])
    put(px, cx + 1, cy + 1, yellow[1])

    return img


def draw_ship_in_bottle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    green = C["green"]
    midori = C["midori"]
    teal = C["teal"]
    wood = C["wood"]
    cedar = C["cedar"]
    red = C["red"]
    cream = C["cream"]
    straw = C["straw"]
    asphalt = C["asphalt"]

    # 1. Soft opaque contact shadow under the oak stand
    hline(px, 5, 21, 29, asphalt[0])
    put(px, 5, 29, asphalt[1])
    put(px, 21, 29, asphalt[1])
    put(px, 22, 29, asphalt[2])
    hline(px, 9, 16, 28, asphalt[0])
    put(px, 22, 28, asphalt[1])

    # 2. Forked oak stand base board (3/4 top-down deck & arched feet, x=4..21, y=23..28)
    hline(px, 5, 20, 23, wood[0])
    for y in range(24, 28):
        put(px, 4, y, wood[0])
        put(px, 21, y, wood[0])

    # Top horizontal plane of stand (y=23..25) with cast shadow from bottle in center
    hline(px, 9, 16, 23, wood[2])
    hline(px, 5, 8, 24, wood[5])
    hline(px, 9, 16, 24, wood[4])
    hline(px, 17, 20, 24, wood[5])

    hline(px, 5, 13, 25, cedar[5])
    hline(px, 14, 20, 25, wood[6])

    # Front vertical apron and two sturdy feet (y=26..28)
    hline(px, 5, 8, 26, wood[3])
    hline(px, 9, 16, 26, wood[2])
    hline(px, 17, 20, 26, wood[2])

    hline(px, 5, 8, 27, wood[2])
    hline(px, 9, 16, 27, wood[0])  # Arched cutout underside
    hline(px, 17, 20, 27, wood[1])

    hline(px, 5, 8, 28, wood[0])
    hline(px, 17, 20, 28, wood[0])

    # 3. Long green glass bottle lying sideways (x=1..27, y=6..22)
    bottle_spans = {
        1: (10, 18),
        2: (8, 20),
        3: (7, 21),
        20: (6, 22),
        21: (7, 21),
        22: (8, 20),
        23: (9, 19),
        24: (10, 18),
        25: (11, 17),
        26: (11, 17),
        27: (10, 18),  # Flared glass bottle mouth rim
    }
    for x in range(4, 20):
        bottle_spans[x] = (6, 22)

    # Fill glass interior & outlines
    for x, (yt, yb) in bottle_spans.items():
        for y in range(yt, yb + 1):
            # Determine 4-connected outline
            is_edge = (y == yt) or (y == yb) or (x == 1)
            if not is_edge:
                if (x - 1) in bottle_spans:
                    pyt, pyb = bottle_spans[x - 1]
                    if y < pyt or y > pyb:
                        is_edge = True
                if (x + 1) in bottle_spans and x < 27:
                    nyt, nyb = bottle_spans[x + 1]
                    if y < nyt or y > nyb:
                        is_edge = True

            if is_edge:
                put(px, x, y, green[0])
            else:
                # Cylindrical top-to-bottom glass shading (3/4 top-down light from top-left)
                frac = (y - yt) / max(1, (yb - yt))
                if frac <= 0.16:
                    col = green[3]
                elif frac <= 0.35:
                    col = midori[3]
                elif frac <= 0.65:
                    col = midori[2]
                elif frac <= 0.85:
                    col = green[1]
                else:
                    col = midori[1]
                put(px, x, y, col)

    # 3/4 Cylindrical base ellipse inside left end of bottle (x=2..4)
    vline(px, 2, 10, 18, green[1])
    vline(px, 3, 9, 13, green[3])
    vline(px, 3, 14, 19, green[1])
    vline(px, 4, 8, 12, midori[5])
    vline(px, 4, 13, 17, midori[3])

    # Cork visible inside narrow glass neck (x=25..26, y=13..15, tinted by green glass)
    for x in (25, 26):
        put(px, x, 13, straw[3])
        put(px, x, 14, straw[2])
        put(px, x, 15, straw[1])

    # Flared glass mouth collar details at x=27
    put(px, 27, 10, green[0])
    put(px, 27, 11, midori[7])
    put(px, 27, 12, green[5])
    put(px, 27, 13, green[3])
    put(px, 27, 14, midori[4])
    put(px, 27, 15, green[2])
    put(px, 27, 16, green[1])
    put(px, 27, 17, green[1])
    put(px, 27, 18, green[0])

    # 4. Cork stopper sticking out of the bottle neck on the right (x=28..30, y=11..17)
    hline(px, 28, 29, 11, cedar[0])
    hline(px, 28, 29, 17, cedar[0])
    vline(px, 30, 12, 16, cedar[0])

    # Cork top plane (lit) & textured front face
    put(px, 28, 12, cedar[6])
    put(px, 29, 12, cedar[5])
    put(px, 28, 13, cedar[5])
    put(px, 29, 13, cedar[4])
    put(px, 28, 14, cedar[3])  # Cork pore texture
    put(px, 29, 14, cedar[4])
    put(px, 28, 15, cedar[3])
    put(px, 29, 15, cedar[2])
    put(px, 28, 16, cedar[2])
    put(px, 29, 16, cedar[1])

    # 5. 3/4 Top-down sea bed inside lower bottle (x=4..21, y=18..20)
    hline(px, 5, 21, 18, teal[3])
    for x in (6, 10, 15, 20):
        put(px, x, 18, teal[4])
    hline(px, 4, 21, 19, teal[2])
    hline(px, 4, 20, 20, teal[1])
    # Lower glass wall internal reflection glint (y=21)
    hline(px, 8, 17, 21, green[2])
    hline(px, 10, 15, 21, green[3])

    # 6. Tiny sailing ship inside bottle (seen from side in 3/4 view, 3 triangular sails)
    # Three dark wooden masts of staggered heights + bowsprit
    vline(px, 6, 12, 15, wood[1])
    put(px, 6, 11, wood[4])

    vline(px, 11, 10, 16, wood[1])
    put(px, 11, 9, wood[4])

    vline(px, 17, 11, 16, wood[1])
    put(px, 17, 10, wood[4])

    # Bowsprit spar pointing right toward the bottle neck
    put(px, 21, 15, wood[5])
    put(px, 22, 15, wood[6])

    # Long red model hull with 3/4 visible cedar deck top (x=6..20, y=16..19)
    put(px, 6, 16, cedar[3])
    put(px, 7, 16, cedar[4])
    put(px, 8, 16, red[4])
    hline(px, 9, 17, 17, cedar[4])  # 3/4 top-down wooden ship deck
    put(px, 6, 17, red[2])
    put(px, 7, 17, red[3])
    put(px, 8, 17, red[4])
    put(px, 18, 17, red[4])
    put(px, 19, 17, red[3])
    put(px, 19, 16, red[4])
    put(px, 20, 16, red[3])  # Sharp clipper bow

    # Crimson hull side (y=18..19)
    put(px, 6, 18, red[1])
    put(px, 7, 18, red[3])
    put(px, 8, 18, red[4])
    put(px, 9, 18, red[4])
    put(px, 10, 18, red[3])
    put(px, 11, 18, red[3])
    hline(px, 12, 16, 18, red[2])
    hline(px, 17, 19, 18, red[1])

    hline(px, 7, 11, 19, red[2])
    hline(px, 13, 16, 19, red[1])
    # Tiny sea-foam ripples along waterline
    put(px, 12, 19, teal[5])
    put(px, 17, 19, teal[4])
    put(px, 18, 19, teal[5])

    # Sail 1: Aft triangular cream sail (x=7..9, y=12..15)
    put(px, 7, 12, cream[6])
    put(px, 7, 13, cream[6])
    put(px, 8, 13, cream[5])
    put(px, 7, 14, cream[5])
    put(px, 8, 14, cream[4])
    put(px, 7, 15, cream[4])
    put(px, 8, 15, cream[3])
    put(px, 9, 15, cream[2])

    # Sail 2: Center tall mainmast triangular cream sail (x=12..15, y=10..15)
    put(px, 12, 10, cream[6])
    put(px, 12, 11, cream[6])
    put(px, 13, 11, cream[5])
    put(px, 12, 12, cream[6])
    put(px, 13, 12, cream[5])
    put(px, 12, 13, cream[5])
    put(px, 13, 13, cream[4])
    put(px, 14, 13, cream[3])
    put(px, 12, 14, cream[5])
    put(px, 13, 14, cream[4])
    put(px, 14, 14, cream[3])
    put(px, 12, 15, cream[4])
    put(px, 13, 15, cream[3])
    put(px, 14, 15, cream[3])
    put(px, 15, 15, cream[2])

    # Sail 3: Fore triangular jib sail (x=18..20, y=11..15)
    put(px, 18, 11, cream[6])
    put(px, 18, 12, cream[6])
    put(px, 19, 12, cream[5])
    put(px, 18, 13, cream[5])
    put(px, 19, 13, cream[4])
    put(px, 18, 14, cream[5])
    put(px, 19, 14, cream[3])
    put(px, 20, 14, cream[2])
    put(px, 18, 15, cream[4])
    put(px, 19, 15, cream[3])
    put(px, 20, 15, cream[2])

    # 7. Crisp top-plane glass specular highlight streak & shoulder reflections
    put(px, 5, 8, green[5])
    hline(px, 6, 17, 8, midori[7])
    hline(px, 18, 19, 8, green[5])
    put(px, 20, 8, green[4])
    put(px, 21, 9, midori[7])
    put(px, 22, 10, green[5])
    put(px, 23, 11, green[4])
    put(px, 25, 12, green[5])
    put(px, 26, 12, midori[6])
    # Secondary soft glass surface glints on empty ends
    put(px, 5, 13, midori[5])
    put(px, 5, 14, midori[4])
    put(px, 22, 12, midori[5])
    put(px, 21, 13, midori[4])

    # 8. Front forked oak cradle prongs overlapping lower bottle belly (x=5..8 and x=17..20)
    # Left front cradle prong (y=20..25)
    hline(px, 6, 7, 20, wood[0])
    put(px, 5, 21, wood[0])
    put(px, 6, 21, cedar[5])
    put(px, 7, 21, wood[6])
    put(px, 8, 21, wood[0])
    for y in range(22, 25):
        put(px, 5, y, wood[0])
        put(px, 6, y, wood[5])
        put(px, 7, y, wood[4])
        put(px, 8, y, wood[0])

    # Right front cradle prong (y=20..25)
    hline(px, 18, 19, 20, wood[0])
    put(px, 17, 21, wood[0])
    put(px, 18, 21, wood[6])
    put(px, 19, 21, wood[5])
    put(px, 20, 21, wood[0])
    for y in range(22, 25):
        put(px, 17, y, wood[0])
        put(px, 18, y, wood[4])
        put(px, 19, y, wood[3])
        put(px, 20, y, wood[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-helm-wheel": draw_helm_wheel(),
        "fa-harbor-ship-in-bottle": draw_ship_in_bottle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()