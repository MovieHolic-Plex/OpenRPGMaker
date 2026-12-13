import math
import os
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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def build_ramps():
    ramps = {}
    valid_rgb = set()
    for name, shades in PALETTE.items():
        rgba_list = []
        for s in shades:
            rgb = hex_to_rgb(s)
            valid_rgb.add(rgb)
            rgba_list.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = rgba_list
    return ramps, valid_rgb


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def fill_rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < w and 0 <= y < h:
                px[x, y] = color


def draw_spoked_wheel(px, w, h, cx, cy, R, is_far=False):
    max_x_map = {6: 2, 5: 4, 4: 5, 3: 5, 2: 6, 1: 6, 0: 6}
    inner_max_map = {4: 2, 3: 3, 2: 4, 1: 4, 0: 4}

    def in_circle(dx, dy):
        if abs(dy) > 6:
            return False
        return abs(dx) <= max_x_map[abs(dy)]

    def in_inner(dx, dy):
        if abs(dy) > 4:
            return False
        return abs(dx) <= inner_max_map[abs(dy)]

    steel = R["steel"]
    wood = R["darkwood"] if is_far else R["wood"]
    ink = R["ink"]
    pavement = R["pavement"]

    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if not in_circle(dx, dy):
                continue
            x, y = cx + dx, cy + dy
            if is_far and y > 11:
                continue

            is_outer = (
                not in_circle(dx - 1, dy)
                or not in_circle(dx + 1, dy)
                or not in_circle(dx, dy - 1)
                or not in_circle(dx, dy + 1)
            )
            lit = (dx + dy) < 0

            if is_outer:
                if is_far:
                    col = steel[1] if lit else steel[0]
                else:
                    if dx + dy <= -4:
                        col = steel[3]
                    elif lit:
                        col = steel[2]
                    elif dx + dy >= 5:
                        col = steel[0]
                    else:
                        col = steel[1]
                put(px, w, h, x, y, col)
            elif not in_inner(dx, dy):
                if is_far:
                    col = wood[4] if lit else wood[2]
                else:
                    if dx + dy <= -3:
                        col = wood[6]
                    elif lit:
                        col = wood[5]
                    elif dx + dy <= 2:
                        col = wood[4]
                    else:
                        col = wood[2]
                put(px, w, h, x, y, col)
            else:
                # Hub and 8 spokes
                if abs(dx) <= 1 and abs(dy) <= 1:
                    if dx == 0 and dy == 0:
                        col = steel[3] if is_far else steel[5]
                    elif dx == -1 and dy == -1:
                        col = steel[4] if is_far else steel[6]
                    elif dx == 1 and dy == 1:
                        col = steel[0] if is_far else steel[1]
                    elif dx + dy < 0:
                        col = wood[4] if is_far else wood[5]
                    else:
                        col = wood[2] if is_far else wood[3]
                    put(px, w, h, x, y, col)
                elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    if is_far:
                        col = wood[3] if lit else wood[1]
                    else:
                        col = wood[5] if lit else wood[3]
                    put(px, w, h, x, y, col)
                else:
                    # Recessed gap between spokes
                    if is_far:
                        col = wood[0]
                    elif dy <= 0:
                        col = wood[0]
                    else:
                        col = ink[0] if abs(dx) <= 2 else pavement[0]
                    put(px, w, h, x, y, col)


def draw_gourd_water_cart(R):
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    random.seed(104)

    ink = R["ink"]
    pavement = R["pavement"]
    steel = R["steel"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    straw = R["straw"]
    red = R["red"]
    yellow = R["yellow"]
    teal = R["teal"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    fill_rect(px, w, h, 16, 25, 43, 26, pavement[0])
    fill_rect(px, w, h, 15, 27, 44, 28, pavement[0])
    fill_rect(px, w, h, 18, 26, 41, 28, ink[0])
    fill_rect(px, w, h, 22, 29, 38, 29, pavement[0])
    fill_rect(px, w, h, 25, 29, 36, 29, ink[0])
    fill_rect(px, w, h, 25, 30, 36, 30, pavement[0])
    fill_rect(px, w, h, 28, 30, 34, 30, ink[0])
    # Shadow under front prop leg
    fill_rect(px, w, h, 9, 28, 13, 29, pavement[0])
    fill_rect(px, w, h, 10, 28, 12, 29, ink[0])

    # 2. Far wheel peeking behind back rail on right side of axle (cx=31)
    draw_spoked_wheel(px, w, h, cx=31, cy=13, R=R, is_far=True)

    # 3. Pull handle assembly in front (two parallel shafts in 3/4 view + crossbar + prop leg)
    # Far shaft (y=12..15, x=4..13)
    fill_rect(px, w, h, 4, 12, 13, 12, wood[0])
    fill_rect(px, w, h, 4, 13, 13, 13, wood[5])
    fill_rect(px, w, h, 4, 14, 13, 14, wood[2])
    fill_rect(px, w, h, 4, 15, 13, 15, wood[0])

    # Near shaft (y=19..22, x=4..13)
    fill_rect(px, w, h, 4, 19, 13, 19, wood[0])
    fill_rect(px, w, h, 4, 20, 13, 20, wood[6])
    fill_rect(px, w, h, 10, 20, 13, 20, wood[5])
    fill_rect(px, w, h, 4, 21, 13, 21, wood[3])
    fill_rect(px, w, h, 4, 22, 13, 22, wood[0])

    # Middle cross-brace between parallel shafts (x=8..10, y=15..19)
    fill_rect(px, w, h, 8, 15, 8, 19, wood[0])
    fill_rect(px, w, h, 9, 14, 9, 20, wood[5])
    fill_rect(px, w, h, 10, 14, 10, 20, wood[3])
    fill_rect(px, w, h, 11, 15, 11, 19, wood[0])

    # Front wooden crossbar grip (x=2..4, y=11..23)
    fill_rect(px, w, h, 2, 12, 2, 22, wood[0])
    put(px, w, h, 3, 11, wood[0])
    put(px, w, h, 3, 23, wood[0])
    fill_rect(px, w, h, 4, 11, 4, 12, wood[0])
    fill_rect(px, w, h, 4, 16, 4, 18, wood[0])
    fill_rect(px, w, h, 4, 22, 4, 23, wood[0])
    fill_rect(px, w, h, 3, 12, 3, 15, wood[6])
    fill_rect(px, w, h, 3, 16, 3, 19, wood[5])
    fill_rect(px, w, h, 3, 20, 3, 21, wood[4])
    put(px, w, h, 3, 22, wood[2])

    # Iron joint bands on crossbar & cart brackets
    put(px, w, h, 4, 13, steel[5])
    put(px, w, h, 4, 14, steel[2])
    put(px, w, h, 4, 20, steel[5])
    put(px, w, h, 4, 21, steel[2])
    fill_rect(px, w, h, 13, 13, 13, 14, steel[3])
    put(px, w, h, 13, 13, steel[5])
    fill_rect(px, w, h, 13, 20, 13, 21, steel[3])
    put(px, w, h, 13, 20, steel[5])

    # Front support prop leg under near shaft (x=10..12, y=22..28)
    fill_rect(px, w, h, 10, 23, 10, 28, wood[0])
    fill_rect(px, w, h, 12, 23, 12, 28, wood[0])
    fill_rect(px, w, h, 11, 22, 11, 24, wood[4])
    fill_rect(px, w, h, 11, 25, 11, 27, wood[2])
    put(px, w, h, 11, 28, steel[3])
    put(px, w, h, 10, 28, steel[0])
    put(px, w, h, 12, 28, steel[0])

    # 4. Wooden cart bed / tray (3/4 top-down box: top plane y=10..19, front face y=20..24)
    # Outer back & side outlines
    fill_rect(px, w, h, 14, 10, 45, 10, wood[0])
    fill_rect(px, w, h, 14, 10, 14, 24, wood[0])
    fill_rect(px, w, h, 45, 10, 45, 24, wood[0])

    # Back rail (y=11..12)
    fill_rect(px, w, h, 15, 11, 44, 11, wood[5])
    fill_rect(px, w, h, 35, 11, 44, 11, wood[4])
    fill_rect(px, w, h, 15, 12, 44, 12, wood[2])

    # Interior floor planks (visible 3/4 top plane: x=16..43, y=13..18)
    for y in range(13, 19):
        base = wood[4] if y % 2 == 1 else wood[3]
        for x in range(16, 44):
            c = base
            if x < 21 and y % 2 == 1:
                c = wood[5]
            elif x > 40 and y % 2 == 0:
                c = wood[2]
            put(px, w, h, x, y, c)
    # Plank seams & subtle wood grain on deck
    for x in range(16, 44):
        if x % 7 == 0:
            put(px, w, h, x, 14, wood[1])
            put(px, w, h, x, 17, wood[1])
    fill_rect(px, w, h, 16, 15, 43, 15, wood[2])

    # Left & right side rails (3/4 top edge)
    fill_rect(px, w, h, 15, 11, 15, 18, wood[5])
    fill_rect(px, w, h, 44, 11, 44, 18, wood[4])

    # Back-left and back-right raised corner posts
    fill_rect(px, w, h, 14, 9, 16, 11, wood[0])
    put(px, w, h, 15, 10, wood[6])
    put(px, w, h, 15, 11, wood[4])

    fill_rect(px, w, h, 43, 9, 45, 11, wood[0])
    put(px, w, h, 44, 10, wood[5])
    put(px, w, h, 44, 11, wood[3])

    # Coiled spare rope on the right deck of the cart bed (x=39..43, y=14..17)
    fill_rect(px, w, h, 39, 14, 42, 17, straw[1])
    put(px, w, h, 40, 14, straw[4])
    put(px, w, h, 41, 14, straw[3])
    put(px, w, h, 39, 15, straw[4])
    put(px, w, h, 40, 15, wood[2])
    put(px, w, h, 41, 15, straw[2])
    put(px, w, h, 42, 15, straw[3])
    put(px, w, h, 39, 16, straw[3])
    put(px, w, h, 40, 16, straw[4])
    put(px, w, h, 41, 16, straw[3])
    put(px, w, h, 42, 16, straw[1])

    # Straw bedding nest cushioning the gourd inside the cart bed
    straw_pts = [
        (16, 17, straw[4]), (17, 16, straw[3]), (17, 18, straw[5]), (18, 18, straw[3]),
        (19, 18, straw[4]), (35, 18, straw[3]), (36, 17, straw[4]), (37, 18, straw[5]),
        (38, 17, straw[3]), (38, 18, straw[2]), (39, 18, straw[4]),
    ]
    for sx, sy, sc in straw_pts:
        put(px, w, h, sx, sy, sc)

    # 5. Big Upright Bottle Gourd Water Container (centered at gx=27, y=1..18)
    gx = 27
    gourd_hw = {
        4: 3,
        5: 4,
        6: 5,
        7: 5,
        8: 4,
        9: 3,
        10: 3,
        11: 5,
        12: 7,
        13: 9,
        14: 10,
        15: 10,
        16: 10,
        17: 9,
        18: 8,
    }
    stopper_hw = {1: 1, 2: 2, 3: 2}

    def in_gourd(x, y):
        if y in gourd_hw:
            return abs(x - gx) <= gourd_hw[y]
        return False

    def in_gourd_or_stopper(x, y):
        if y in stopper_hw and abs(x - gx) <= stopper_hw[y]:
            return True
        return in_gourd(x, y)

    # Draw tan gourd body with 3D dual-bulb spherical shading + organic longitudinal ribs
    for y, hw in gourd_hw.items():
        for x in range(gx - hw, gx + hw + 1):
            is_edge = (
                not in_gourd_or_stopper(x - 1, y)
                or not in_gourd_or_stopper(x + 1, y)
                or not in_gourd_or_stopper(x, y - 1)
            )
            if is_edge:
                put(px, w, h, x, y, cedar[0])
                continue

            if y == 4:
                # Flared mouth lip around cork
                if x < gx:
                    put(px, w, h, x, y, cedar[6])
                elif x == gx:
                    put(px, w, h, x, y, cedar[5])
                else:
                    put(px, w, h, x, y, cedar[3])
                continue

            if y <= 8:
                # Upper bulb spherical lighting (light from top-left)
                lx = (x - (gx - 1.8)) / 4.8
                ly = (y - 5.8) / 3.0
            elif y <= 10:
                # Pinched waist
                lx = (x - (gx - 1.0)) / 3.5
                ly = 0.4
            else:
                # Big lower belly spherical lighting
                lx = (x - (gx - 3.5)) / 9.5
                ly = (y - 12.8) / 5.5

            dist = math.sqrt(lx * lx + ly * ly)

            # Subtle curved longitudinal gourd rib modulation
            norm_dx = (x - gx) / max(1.0, float(hw))
            rib = 0.06 if abs(abs(norm_dx) - 0.42) < 0.11 else 0.0
            val = dist + rib

            if val < 0.26:
                col = cream[5]
            elif val < 0.46:
                col = cedar[6]
            elif val < 0.72:
                col = cedar[5]
            elif val < 0.98:
                col = cedar[4]
            elif val < 1.24:
                col = cedar[3]
            elif val < 1.48:
                col = cedar[2]
            else:
                col = cedar[1]

            put(px, w, h, x, y, col)

    # Turquoise stopper + cork collar in the gourd's top mouth (y=1..4)
    # Top outline & carved turquoise cap
    fill_rect(px, w, h, 26, 1, 28, 1, teal[0])
    put(px, w, h, 25, 2, teal[0])
    put(px, w, h, 26, 2, teal[5])
    put(px, w, h, 27, 2, teal[4])
    put(px, w, h, 28, 2, teal[3])
    put(px, w, h, 29, 2, teal[0])

    put(px, w, h, 25, 3, teal[0])
    put(px, w, h, 26, 3, teal[4])
    put(px, w, h, 27, 3, teal[3])
    put(px, w, h, 28, 3, teal[1])
    put(px, w, h, 29, 3, teal[0])

    # Cork plug ring seated inside the flared mouth rim at y=4
    put(px, w, h, 25, 4, straw[1])
    put(px, w, h, 26, 4, straw[5])
    put(px, w, h, 27, 4, straw[4])
    put(px, w, h, 28, 4, straw[2])
    put(px, w, h, 29, 4, straw[0])

    # 6. Broad red strap curving across the gourd's big lower belly (3/4 cylinder wrap)
    for x in range(17, 38):
        adx = abs(x - gx)
        curve = 1 if adx <= 5 else 0
        y_top = 13 + curve
        y_bot = 15 + curve

        if x == 17 or x == 37:
            put(px, w, h, x, 14, red[0])
            put(px, w, h, x, 15, red[0])
            continue

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                if x < 23:
                    col = red[5]
                elif x < 31:
                    col = red[4]
                else:
                    col = red[2]
            elif y == y_bot:
                if x < 24:
                    col = red[1]
                else:
                    col = red[0]
            else:
                if x < 22:
                    col = red[4]
                elif x < 29:
                    col = red[3]
                elif x < 34:
                    col = red[2]
                else:
                    col = red[1]
            put(px, w, h, x, y, col)

    # Brass caravan buckle on the broad red belly strap (x=26..28, y=14..16)
    put(px, w, h, 26, 14, yellow[5])
    put(px, w, h, 27, 14, yellow[4])
    put(px, w, h, 28, 14, yellow[3])
    put(px, w, h, 26, 15, yellow[4])
    put(px, w, h, 27, 15, red[2])
    put(px, w, h, 28, 15, yellow[2])
    put(px, w, h, 26, 16, yellow[3])
    put(px, w, h, 27, 16, yellow[2])
    put(px, w, h, 28, 16, yellow[0])

    # 7. Braided rope collar at waist + 4 taut tie-down ropes anchored to cart corners
    # Waist rope collar (x=23..31, y=9..10)
    put(px, w, h, 23, 9, straw[0])
    put(px, w, h, 23, 10, straw[2])
    put(px, w, h, 31, 9, straw[0])
    put(px, w, h, 31, 10, straw[1])
    for x in range(24, 31):
        c_top = cream[4] if x % 2 == 0 else straw[4]
        c_bot = straw[2] if x < 28 else straw[1]
        if x == 24 or x == 30:
            put(px, w, h, x, 9, c_top)
            put(px, w, h, x, 10, straw[0])
        else:
            put(px, w, h, x, 9, straw[1])
            put(px, w, h, x, 10, c_top)
            put(px, w, h, x, 11, c_bot)

    # Back-left tie-down rope: waist (23,9) -> back-left post (16,11)
    bl_rope = [(22, 9), (21, 10), (20, 10), (19, 10), (18, 11), (17, 11), (16, 11)]
    for rx, ry in bl_rope:
        put(px, w, h, rx, ry, straw[4])
        put(px, w, h, rx, ry + 1, straw[0])

    # Back-right tie-down rope: waist (31,9) -> back-right post (43,11)
    br_rope = [
        (32, 9), (33, 10), (34, 10), (35, 10), (36, 10), (37, 10),
        (38, 11), (39, 11), (40, 11), (41, 11), (42, 11), (43, 11),
    ]
    for rx, ry in br_rope:
        put(px, w, h, rx, ry, straw[3])
        put(px, w, h, rx, ry + 1, straw[0])

    # Front-left tie-down rope: waist (23,10) -> front-left post (16,18)
    fl_rope = [(22, 11), (21, 12), (20, 13), (19, 14), (18, 15), (17, 16), (16, 17), (16, 18)]
    for rx, ry in fl_rope:
        put(px, w, h, rx, ry, cream[4])
        put(px, w, h, rx + 1, ry, straw[1])

    # Front-right tie-down rope: waist (31,10) -> front-right post (43,18)
    fr_rope = [
        (32, 11), (33, 11), (34, 12), (35, 13), (36, 13), (37, 14),
        (38, 15), (39, 15), (40, 16), (41, 17), (42, 17), (43, 18),
    ]
    for rx, ry in fr_rope:
        put(px, w, h, rx, ry, straw[4])
        put(px, w, h, rx, ry + 1, straw[0])

    # 8. Front rail & front vertical face of wooden cart bed (occludes bottom of gourd)
    # Front rail top lip (y=19)
    fill_rect(px, w, h, 16, 19, 29, 19, wood[6])
    fill_rect(px, w, h, 30, 19, 43, 19, wood[5])
    # Front side planks (y=20..23) + bottom outline (y=24)
    fill_rect(px, w, h, 16, 20, 43, 21, wood[4])
    fill_rect(px, w, h, 34, 20, 43, 21, wood[3])
    fill_rect(px, w, h, 16, 22, 43, 22, wood[1])  # horizontal plank groove
    fill_rect(px, w, h, 16, 23, 43, 23, wood[3])
    fill_rect(px, w, h, 34, 23, 43, 23, wood[2])
    fill_rect(px, w, h, 14, 24, 45, 24, wood[0])

    # Vertical wooden battens & iron rivets on cart front face
    for bx in (21, 40):
        put(px, w, h, bx, 20, steel[4])
        put(px, w, h, bx, 21, wood[2])
        put(px, w, h, bx, 22, wood[1])
        put(px, w, h, bx, 23, steel[2])

    # Front-left corner post (x=14..15, y=17..24)
    fill_rect(px, w, h, 14, 17, 16, 18, wood[0])
    put(px, w, h, 15, 18, wood[6])
    fill_rect(px, w, h, 15, 19, 15, 23, wood[4])
    put(px, w, h, 14, 21, steel[0])
    put(px, w, h, 15, 21, steel[4])
    put(px, w, h, 16, 21, steel[2])

    # Front-right corner post (x=44..45, y=17..24) + rear steel tie ring (x=46)
    fill_rect(px, w, h, 43, 17, 45, 18, wood[0])
    put(px, w, h, 44, 18, wood[5])
    fill_rect(px, w, h, 44, 19, 44, 23, wood[2])
    put(px, w, h, 43, 21, steel[2])
    put(px, w, h, 44, 21, steel[3])
    put(px, w, h, 45, 21, steel[0])
    # Rear hitch ring on right end
    put(px, w, h, 46, 19, steel[0])
    put(px, w, h, 46, 20, steel[3])
    put(px, w, h, 46, 21, steel[0])

    # 9. Foreground spoked wooden wheel with iron tire & steel hub (cx=31, cy=24)
    draw_spoked_wheel(px, w, h, cx=31, cy=24, R=R, is_far=False)

    return img


def validate_sprite(img, valid_rgb, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in valid_rgb:
                    raise ValueError(
                        f"Color {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) is not in palette"
                    )
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    ramps, valid_rgb = build_ramps()

    sprite_id = "fa-caravan-gourd-water-cart"
    img = draw_gourd_water_cart(ramps)
    validate_sprite(img, valid_rgb, (48, 32))

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()