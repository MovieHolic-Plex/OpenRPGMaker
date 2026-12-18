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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def draw_outlined_layer(img, core_pixels, outline_col):
    for (x, y) in core_pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in core_pixels:
                px(img, nx, ny, outline_col)
    for (x, y), col in core_pixels.items():
        px(img, x, y, col)


def draw_wooden_wheel(img, cx, cy, is_far=False):
    outline = PAL["darkwood"][0] if is_far else PAL["wood"][0]
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                x, y = cx + dx, cy + dy
                if d2 >= 8:
                    px(img, x, y, outline)
                else:
                    if is_far:
                        if dx + dy <= -1:
                            col = PAL["wood"][3]
                        elif dx + dy >= 2:
                            col = PAL["wood"][1]
                        else:
                            col = PAL["wood"][2]
                    else:
                        if dx + dy <= -2:
                            col = PAL["cedar"][5]
                        elif dx + dy == -1:
                            col = PAL["cedar"][4]
                        elif dx + dy <= 1:
                            col = PAL["wood"][5] if dy <= 0 else PAL["wood"][4]
                        else:
                            col = PAL["wood"][2]
                    px(img, x, y, col)
    if is_far:
        px(img, cx, cy, PAL["darkwood"][1])
    else:
        px(img, cx, cy, PAL["cedar"][6])
        px(img, cx + 1, cy + 1, PAL["wood"][1])


def make_acorn_pram():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the four wheels and low hull
    hline(img, 5, 23, 27, PAL["pavement"][0])
    hline(img, 4, 24, 28, PAL["pavement"][0])
    hline(img, 7, 13, 29, PAL["pavement"][0])
    hline(img, 17, 23, 29, PAL["pavement"][0])
    hline(img, 8, 11, 30, PAL["pavement"][0])
    hline(img, 18, 22, 30, PAL["pavement"][0])
    hline(img, 6, 12, 28, PAL["ink"][0])
    hline(img, 17, 23, 28, PAL["ink"][0])
    hline(img, 8, 11, 29, PAL["ink"][0])
    hline(img, 19, 22, 29, PAL["ink"][0])

    # 2. Far-side wooden disk wheels + far axle struts
    draw_wooden_wheel(img, 5, 23, is_far=True)
    draw_wooden_wheel(img, 16, 23, is_far=True)
    draw.line([(6, 20), (5, 22)], fill=PAL["darkwood"][0])
    draw.line([(16, 20), (16, 22)], fill=PAL["darkwood"][0])

    # 3. Curled twig handle rising above the rear acorn rim
    twig_core = {}
    # Lower fork brace from rear cap
    for pt in [(23, 14), (24, 13), (25, 12), (25, 11), (25, 10)]:
        twig_core[pt] = PAL["wood"][3]
    # Main stem ascending and spiraling into an open twig curl
    stem_pts = [
        (22, 11), (23, 11), (22, 10), (23, 10),
        (23, 9), (24, 9), (23, 8), (24, 8),
        (24, 7), (24, 6), (25, 5), (25, 4),
        (26, 3), (27, 3), (28, 4),
        (29, 5), (29, 6), (29, 7),
        (28, 8), (27, 9), (26, 9),
        (25, 8), (25, 7),
    ]
    for (tx, ty) in stem_pts:
        if ty <= 4 or (tx <= 24 and ty <= 9):
            twig_core[(tx, ty)] = PAL["cedar"][5]
        elif ty <= 6 or tx <= 26:
            twig_core[(tx, ty)] = PAL["wood"][5]
        else:
            twig_core[(tx, ty)] = PAL["wood"][3]
    twig_core[(26, 3)] = PAL["cedar"][6]
    twig_core[(25, 7)] = PAL["cedar"][4]
    draw_outlined_layer(img, twig_core, PAL["darkwood"][0])

    # 4. Hollow acorn half: far rim & 3/4 open top basin with pink petal quilt tucked inside
    far_top = {
        3: 13, 4: 12, 5: 11, 6: 11, 7: 10, 8: 10, 9: 9,
        10: 9, 11: 9, 12: 9, 13: 9, 14: 9, 15: 9, 16: 9, 17: 9, 18: 9, 19: 9,
    }
    near_rim = {
        3: 14, 4: 14, 5: 15, 6: 15, 7: 15, 8: 16,
        9: 16, 10: 16, 11: 16, 12: 16, 13: 16, 14: 16, 15: 16, 16: 16,
        17: 15, 18: 15, 19: 15,
    }

    for x in range(3, 20):
        yt = far_top[x]
        px(img, x, yt, PAL["wood"][0])
        if x >= 5:
            px(img, x, yt + 1, PAL["cedar"][4] if x < 15 else PAL["wood"][4])

    # Pink petal quilt filling the hollow interior (x=5..19, between far rim and near cut rim)
    for x in range(5, 20):
        y1 = far_top[x] + 1 if x >= 9 else far_top[x] + 1
        y2 = near_rim[x] - 1
        for y in range(y1, y2 + 1):
            px(img, x, y, PAL["pink"][3])

    # Layered scalloped flower-petal folds on the quilt
    # Left tucked petal lobe (x=5..9)
    for x in range(6, 9):
        px(img, x, 12, PAL["pink"][4])
        px(img, x, 13, PAL["pink"][4])
    px(img, 7, 12, PAL["pink"][5])
    px(img, 5, 13, PAL["pink"][2])
    # Scallop seam 1
    px(img, 9, 11, PAL["pink"][2])
    px(img, 10, 12, PAL["pink"][1])
    px(img, 10, 13, PAL["pink"][1])
    px(img, 9, 14, PAL["pink"][1])

    # Middle plump petal lobe (x=10..14)
    for x in range(10, 15):
        for y in range(10, 15):
            if (x == 10 and y in (12, 13)):
                continue
            px(img, x, y, PAL["pink"][4])
    hline(img, 11, 13, 11, PAL["pink"][5])
    hline(img, 12, 13, 12, PAL["pink"][5])
    # Scallop seam 2
    px(img, 14, 11, PAL["pink"][2])
    px(img, 15, 12, PAL["pink"][1])
    px(img, 15, 13, PAL["pink"][1])
    px(img, 14, 14, PAL["pink"][1])

    # Right overlapping head petal / quilted pillow tuck (x=15..19)
    for x in range(15, 20):
        for y in range(10, 15):
            if x == 15 and y in (12, 13):
                continue
            px(img, x, y, PAL["pink"][4])
    hline(img, 16, 18, 10, PAL["pink"][5])
    hline(img, 16, 18, 11, PAL["pink"][5])
    px(img, 17, 12, PAL["pink"][5])
    # Soft tuck shadow along inner lower rim & cap wall
    for x in range(6, 19):
        px(img, x, near_rim[x] - 1, PAL["pink"][2] if x % 5 != 0 else PAL["pink"][1])
    px(img, 9, 15, PAL["pink"][0])
    px(img, 14, 15, PAL["pink"][0])
    vline(img, 19, 11, 14, PAL["pink"][1])
    px(img, 19, 14, PAL["pink"][0])

    # 5. Front face & pointed nose of smooth hollow acorn shell
    px(img, 1, 14, PAL["wood"][0])
    px(img, 2, 13, PAL["wood"][0])
    px(img, 2, 14, PAL["wood"][4])
    px(img, 2, 15, PAL["wood"][0])

    hull_bot = {
        3: 16, 4: 18, 5: 19, 6: 20, 7: 21, 8: 21,
        9: 22, 10: 22, 11: 22, 12: 22, 13: 22, 14: 22, 15: 22, 16: 22, 17: 22, 18: 22,
    }
    for x in range(3, 19):
        yr = near_rim[x]
        yb = hull_bot[x]
        # Pale cut nut-wall rim
        if 5 <= x <= 13:
            px(img, x, yr, PAL["cedar"][6])
        elif 4 <= x <= 16:
            px(img, x, yr, PAL["cedar"][5])
        else:
            px(img, x, yr, PAL["cedar"][4])

        # Rounded outer acorn shell below rim
        for y in range(yr + 1, yb):
            rel = y - (yr + 1)
            span = max(1, (yb - 1) - (yr + 1))
            if rel == 0:
                col = PAL["floorwood"][5] if 6 <= x <= 11 else PAL["floorwood"][4]
            elif rel == 1:
                col = PAL["floorwood"][3] if x <= 14 else PAL["wood"][5]
            elif y == yb - 1:
                col = PAL["wood"][2] if x <= 12 else PAL["wood"][1]
            else:
                # Subtle longitudinal acorn nut grain
                col = PAL["wood"][5] if (x + y) % 4 == 0 and x <= 13 else PAL["wood"][4]
            px(img, x, y, col)
        px(img, x, yb, PAL["wood"][0])

    # 6. Textured scaly acorn cap (cupule) wrapping the rear/hood end (x=18..24)
    cap_bounds = {
        19: (8, 22),
        20: (8, 22),
        21: (8, 22),
        22: (9, 21),
        23: (10, 20),
        24: (12, 18),
    }
    for x, (yt, yb) in cap_bounds.items():
        for y in range(yt, yb + 1):
            # Keep quilt visible at x=19, y=10..14
            if x == 19 and 10 <= y <= 14:
                continue
            is_border = (
                y == yt
                or y == yb
                or (x == 24)
                or (x == 23 and (y <= 11 or y >= 19))
                or (x == 22 and (y == 9 or y == 21))
                or (x == 19 and y in (8, 22))
                or (x == 20 and 10 <= y <= 14)
            )
            if is_border:
                px(img, x, y, PAL["darkwood"][0])
            else:
                checker = (x + y) % 2 == 0
                if y <= 12 and x <= 22:
                    col = PAL["soil"][4] if checker else PAL["darkwood"][4]
                elif y <= 17:
                    col = PAL["soil"][3] if checker else PAL["darkwood"][3]
                else:
                    col = PAL["darkwood"][3] if checker else PAL["darkwood"][1]
                px(img, x, y, col)

    # Knobby cap rim teeth overlapping smooth nut shell at x=18..19
    for y in (9, 16, 18, 20):
        px(img, 18, y, PAL["darkwood"][0])
        if y in (16, 18, 20):
            px(img, 19, y, PAL["soil"][3] if y == 16 else PAL["darkwood"][3])
    for y in (15, 17, 19, 21):
        px(img, 19, y, PAL["darkwood"][0])

    # 7. Near-side axle brackets & two foreground wooden disk wheels
    draw.rectangle([8, 22, 10, 23], fill=PAL["darkwood"][0])
    px(img, 9, 22, PAL["wood"][3])
    draw.rectangle([19, 22, 21, 23], fill=PAL["darkwood"][0])
    px(img, 20, 22, PAL["wood"][3])

    draw_wooden_wheel(img, 9, 26, is_far=False)
    draw_wooden_wheel(img, 20, 26, is_far=False)

    return img


def make_leaf_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows beneath both crescent runners
    hline(img, 6, 17, 26, PAL["pavement"][0])
    hline(img, 8, 15, 27, PAL["pavement"][0])
    hline(img, 9, 14, 26, PAL["ink"][0])

    hline(img, 11, 25, 28, PAL["pavement"][0])
    hline(img, 10, 26, 29, PAL["pavement"][0])
    hline(img, 13, 23, 30, PAL["pavement"][0])
    hline(img, 13, 22, 29, PAL["ink"][0])

    # 2. Far crescent twig runner & far support struts (3/4 depth offset up-left)
    far_runner = {}
    for x in range(3, 20):
        yf = int(round(25.0 - 0.065 * (x - 11.8) ** 2))
        far_runner[(x, yf)] = PAL["wood"][2]
        far_runner[(x, yf - 1)] = PAL["wood"][4] if x <= 11 else PAL["wood"][3]
    # Curled tip on front-left of far runner
    far_runner[(3, 19)] = PAL["wood"][4]
    far_runner[(4, 18)] = PAL["cedar"][4]
    # Far support struts & cross-stretcher
    for y in range(20, 24):
        far_runner[(7, y)] = PAL["wood"][3]
        far_runner[(15, y)] = PAL["wood"][2]
    for dx, dy in [(7, 23), (8, 24), (9, 24), (10, 25)]:
        far_runner[(dx, dy)] = PAL["wood"][3]
    draw_outlined_layer(img, far_runner, PAL["darkwood"][0])

    # 3. Broad green leaf curled into a high-backed cupped seat
    row_bounds = {
        2: (16, 21),
        3: (14, 23),
        4: (13, 24),
        5: (13, 25),
        6: (12, 25),
        7: (11, 26),
        8: (10, 26),
        9: (10, 27),
        10: (10, 27),
        11: (10, 27),
        12: (10, 27),
        13: (10, 26),
        14: (9, 26),
        15: (8, 26),
        16: (7, 25),
        17: (6, 25),
        18: (6, 24),
        19: (6, 23),
        20: (7, 22),
        21: (9, 20),
        22: (11, 18),
    }

    # Rolled front/right rim ridge dividing the cupped seat top plane from the exterior underside
    seat_rim_y = {
        7: 19, 8: 19, 9: 20, 10: 20, 11: 20, 12: 20, 13: 20, 14: 20, 15: 20,
        16: 19, 17: 19, 18: 19, 19: 18, 20: 18, 21: 17, 22: 17, 23: 16, 24: 15, 25: 14,
    }

    # Fill leaf interior & exterior planes, then outline in foliage[0]
    leaf_set = set()
    for y, (xl, xr) in row_bounds.items():
        for x in range(xl, xr + 1):
            leaf_set.add((x, y))

    for (x, y) in leaf_set:
        is_edge = any((nx, ny) not in leaf_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            px(img, x, y, PAL["foliage"][0])
            continue

        # Zone A: Forward-curled high apex crest (y=3..5)
        if y == 3:
            col = PAL["foliage"][6] if x <= 20 else PAL["foliage"][5]
        elif y == 4:
            col = PAL["foliage"][6] if 15 <= x <= 19 else PAL["foliage"][5]
        elif y == 5 and x <= 21:
            # Overhang shadow under forward-curled leaf tip
            col = PAL["foliage"][1] if 15 <= x <= 19 else PAL["foliage"][2]
        # Zone C: Rolled seat lip & exterior right/bottom underside of the cupped bowl
        elif x in seat_rim_y and y == seat_rim_y[x]:
            col = PAL["foliage"][6] if x <= 13 else (PAL["foliage"][5] if x <= 21 else PAL["foliage"][4])
        elif x in seat_rim_y and y > seat_rim_y[x]:
            if y >= row_bounds[y][1] or (x >= 18 and y >= 19):
                col = PAL["foliage"][1]
            elif y == seat_rim_y[x] + 1 and x <= 16:
                col = PAL["foliage"][3]
            else:
                col = PAL["foliage"][2]
        # Zone B: Concave high backrest & 3/4 cupped seat basin
        else:
            # Deep cup pocket where backrest curves into seat
            dist_cup = math.hypot((x - 16.0) * 0.85, (y - 15.8) * 1.15)
            if dist_cup < 2.6:
                col = PAL["foliage"][2]
            elif dist_cup < 4.6:
                col = PAL["foliage"][3]
            else:
                # Left curled wing rim catchlight & top-left lit inner right wing
                if x <= row_bounds[y][0] + 2 and y <= 17:
                    col = PAL["foliage"][5]
                elif x >= 20 and 6 <= y <= 14:
                    col = PAL["foliage"][5] if x <= 24 else PAL["foliage"][4]
                elif y >= 17 and x <= 12:
                    col = PAL["foliage"][5]
                else:
                    col = PAL["foliage"][4]
        px(img, x, y, col)

    # Extra crisp curled tip definition at top apex
    px(img, 14, 4, PAL["foliage"][5])
    px(img, 14, 5, PAL["foliage"][0])
    hline(img, 15, 19, 5, PAL["foliage"][0])
    hline(img, 16, 20, 6, PAL["foliage"][2])

    # Lateral secondary leaf veins branching off central midrib
    lateral_veins = [
        [(17, 8), (15, 7), (13, 7)],
        [(19, 8), (21, 7), (23, 8)],
        [(16, 11), (14, 10), (12, 10)],
        [(18, 11), (20, 11), (22, 12)],
        [(14, 15), (12, 15), (10, 16)],
        [(17, 15), (19, 16), (21, 16)],
    ]
    for branch in lateral_veins:
        for idx, (vx, vy) in enumerate(branch):
            px(img, vx, vy, PAL["moss"][5] if idx == 0 else PAL["foliage"][5])

    # Pale central vein descending down the high backrest and curving forward into the cupped seat
    vein_main = [
        (18, 6), (18, 7), (18, 8), (18, 9), (18, 10),
        (17, 11), (17, 12), (17, 13),
        (16, 14), (16, 15),
        (15, 16), (14, 17), (13, 18), (12, 18),
        (11, 19), (10, 19), (9, 19), (8, 19),
    ]
    for idx, (vx, vy) in enumerate(vein_main):
        # Soft bevel next to central midrib so it looks thick and organic
        if vy <= 14:
            px(img, vx + 1, vy, PAL["moss"][5])
        elif vy <= 17:
            px(img, vx + 1, vy, PAL["midori"][6])
        col = PAL["midori"][7] if idx < 15 else PAL["midori"][6]
        px(img, vx, vy, col)

    # 4. Near crescent twig runner & foreground twig legs
    near_runner = {}
    # Front-near and rear-near twig struts under the leaf cup
    for y in range(22, 27):
        near_runner[(11, y)] = PAL["cedar"][4]
        near_runner[(12, y)] = PAL["wood"][3]
    for y in range(20, 27):
        near_runner[(22, y)] = PAL["wood"][4]
        near_runner[(23, y)] = PAL["wood"][2]

    for x in range(7, 29):
        yn = int(round(28.2 - 0.062 * (x - 17.5) ** 2))
        near_runner[(x, yn)] = PAL["wood"][3] if x <= 18 else PAL["wood"][2]
        near_runner[(x, yn - 1)] = PAL["cedar"][5] if x <= 16 else PAL["wood"][4]

    # Curled crescent twig tips at front and back of near runner
    near_runner[(7, 20)] = PAL["cedar"][5]
    near_runner[(8, 20)] = PAL["cedar"][4]
    near_runner[(28, 20)] = PAL["wood"][4]
    near_runner[(27, 20)] = PAL["wood"][3]

    draw_outlined_layer(img, near_runner, PAL["darkwood"][0])

    return img


def make_bluebell_gramophone():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque ground contact shadow
    hline(img, 5, 24, 28, PAL["pavement"][0])
    hline(img, 4, 25, 29, PAL["pavement"][0])
    hline(img, 6, 23, 30, PAL["pavement"][0])
    hline(img, 6, 22, 29, PAL["ink"][0])
    hline(img, 9, 19, 28, PAL["ink"][0])

    # 2. Squat plumwood base in strict 3/4 top-down view (top deck y=18..23, front face y=24..29)
    # Perspective top plane (trapezoid widening slightly forward)
    hline(img, 7, 21, 18, PAL["aka"][0])
    for y, (xl, xr) in [(19, (6, 22)), (20, (5, 23)), (21, (5, 23)), (22, (5, 23))]:
        px(img, xl, y, PAL["aka"][0])
        px(img, xr, y, PAL["aka"][0])
        for x in range(xl + 1, xr):
            if x <= 8 and y >= 20:
                col = PAL["pink"][3]
            elif x <= 17:
                col = PAL["pink"][2]
            else:
                col = PAL["pink"][1]
            px(img, x, y, col)

    # Front-top cornice bevel (y=23)
    px(img, 5, 23, PAL["aka"][0])
    px(img, 23, 23, PAL["aka"][0])
    hline(img, 6, 15, 23, PAL["pink"][3])
    hline(img, 16, 22, 23, PAL["pink"][2])

    # Front cabinet face with molded recessed plumwood panel (y=24..29)
    px(img, 5, 24, PAL["aka"][0])
    px(img, 23, 24, PAL["aka"][0])
    hline(img, 6, 22, 24, PAL["aka"][1])

    for y in range(25, 28):
        px(img, 5, y, PAL["aka"][0])
        px(img, 23, y, PAL["aka"][0])
        # Left lit stile
        px(img, 6, y, PAL["pink"][2])
        px(img, 7, y, PAL["pink"][1])
        # Right shaded stile
        px(img, 21, y, PAL["rooftile"][1])
        px(img, 22, y, PAL["aka"][1])
        # Recessed panel (x=8..20)
        for x in range(8, 21):
            if x in (8, 20) or y == 25:
                col = PAL["aka"][1]
            else:
                col = PAL["pink"][1] if (x + y) % 3 == 0 and x <= 16 else PAL["rooftile"][1]
            px(img, x, y, col)

    # Small gold escutcheon plate on front panel
    px(img, 13, 26, PAL["yellow"][4])
    px(img, 14, 26, PAL["yellow"][5])
    px(img, 15, 26, PAL["yellow"][3])

    # Bottom skirt & squat corner bracket feet (y=28..29)
    px(img, 5, 28, PAL["aka"][0])
    hline(img, 6, 8, 28, PAL["pink"][1])
    hline(img, 9, 19, 28, PAL["aka"][0])
    hline(img, 20, 22, 28, PAL["aka"][1])
    px(img, 23, 28, PAL["aka"][0])

    for fx1, fx2, fill_c in [(5, 8, PAL["rooftile"][1]), (20, 23, PAL["aka"][1])]:
        px(img, fx1, 29, PAL["aka"][0])
        px(img, fx2, 29, PAL["aka"][0])
        hline(img, fx1 + 1, fx2 - 1, 29, PAL["aka"][0])
        hline(img, fx1 + 1, fx2 - 1, 28, fill_c)
    hline(img, 5, 8, 29, PAL["aka"][0])
    hline(img, 20, 23, 29, PAL["aka"][0])

    # 3. Gold winding crank at the right side of the plumwood base
    crank_core = {
        (23, 25): PAL["yellow"][3],
        (24, 25): PAL["yellow"][4],
        (25, 25): PAL["yellow"][3],
        (26, 25): PAL["yellow"][2],
        (26, 24): PAL["yellow"][4],
        (26, 23): PAL["yellow"][4],
        (26, 22): PAL["yellow"][4],
        (26, 21): PAL["yellow"][5],
        (27, 21): PAL["yellow"][5],
        (28, 21): PAL["yellow"][5],
        (29, 21): PAL["yellow"][4],
        (28, 22): PAL["yellow"][3],
        (29, 22): PAL["yellow"][2],
    }
    draw_outlined_layer(img, crank_core, PAL["yellow"][0])
    # Restore base right edge pixel cleanly where crank mounts
    px(img, 23, 24, PAL["aka"][0])
    px(img, 23, 26, PAL["aka"][0])

    # 4. Foreshortened 3/4 black vinyl record resting on top of the plumwood deck
    rec_cx, rec_cy = 13.5, 19.5
    rec_rx, rec_ry = 7.2, 2.7
    rec_pixels = set()
    for y in range(17, 23):
        for x in range(6, 22):
            val = ((x - rec_cx) / rec_rx) ** 2 + ((y - rec_cy) / rec_ry) ** 2
            if val <= 1.0:
                rec_pixels.add((x, y))

    for (x, y) in rec_pixels:
        is_rim = any((nx, ny) not in rec_pixels for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_rim:
            px(img, x, y, PAL["kuro"][0])
        else:
            # Diagonal vinyl sheen bands across the black record
            diag = (x - rec_cx) * 0.55 - (y - rec_cy) * 1.4
            if -1.1 <= diag <= 0.3 and ((x < 12 and y <= 19) or (x > 15 and y >= 20)):
                col = PAL["kuro"][4]
            elif -2.0 <= diag <= 1.2 and ((x < 13 and y <= 20) or (x > 14 and y >= 19)):
                col = PAL["kuro"][3]
            elif (x + y) % 2 == 0:
                col = PAL["kuro"][2]
            else:
                col = PAL["kuro"][1]
            px(img, x, y, col)

    # Record center label & gold spindle pin
    hline(img, 12, 15, 19, PAL["red"][4])
    hline(img, 12, 15, 20, PAL["red"][3])
    px(img, 13, 19, PAL["yellow"][5])
    px(img, 14, 19, PAL["yellow"][3])

    # 5. Curved brass stem rising behind/right of the record & arching forward
    brass_core = {}
    # Rear brass base mount
    for bx in (19, 20, 21):
        brass_core[(bx, 17)] = PAL["yellow"][3] if bx == 20 else PAL["yellow"][2]
        brass_core[(bx, 16)] = PAL["yellow"][4] if bx <= 20 else PAL["yellow"][3]

    # Curved gooseneck brass horn stem
    stem_bands = [
        [(21, 16), (22, 16)],
        [(22, 15), (23, 15)],
        [(23, 14), (24, 14)],
        [(24, 13), (25, 13)],
        [(24, 12), (25, 12)],
        [(24, 11), (25, 11)],
        [(24, 10), (25, 10)],
        [(23, 9), (24, 9)],
        [(22, 8), (23, 8), (24, 8)],
        [(20, 7), (21, 7), (22, 7), (23, 7)],
        [(18, 6), (19, 6), (20, 6), (21, 6)],
        [(17, 7), (18, 7), (19, 7)],
    ]
    for band in stem_bands:
        for idx, (sx, sy) in enumerate(band):
            if sy <= 7 and idx <= 1:
                col = PAL["yellow"][5]
            elif idx == 0:
                col = PAL["yellow"][4]
            elif idx == len(band) - 1 and sy >= 9:
                col = PAL["yellow"][2]
            else:
                col = PAL["yellow"][3]
            brass_core[(sx, sy)] = col

    draw_outlined_layer(img, brass_core, PAL["yellow"][0])

    # Delicate brass tonearm & stylus resting on right groove of the black record
    px(img, 19, 17, PAL["yellow"][4])
    px(img, 18, 18, PAL["yellow"][4])
    px(img, 17, 19, PAL["yellow"][5])
    px(img, 18, 19, PAL["yellow"][0])

    # Small green botanical calyx clasping the base of the violet flower horn
    calyx_core = {
        (16, 6): PAL["foliage"][5],
        (17, 6): PAL["foliage"][4],
        (15, 7): PAL["foliage"][5],
        (16, 7): PAL["foliage"][4],
        (17, 7): PAL["foliage"][3],
        (16, 8): PAL["foliage"][3],
        (17, 8): PAL["foliage"][2],
        (15, 9): PAL["foliage"][2],
    }
    draw_outlined_layer(img, calyx_core, PAL["foliage"][0])

    # 6. Large violet bluebell trumpet flower opening forward above the record
    # Part A: Flaring rear trumpet tube (x=10..16)
    tube_cols = {
        16: (6, 8),
        15: (5, 9),
        14: (4, 10),
        13: (3, 11),
        12: (2, 12),
        11: (2, 13),
    }
    tube_set = set()
    for x, (yt, yb) in tube_cols.items():
        for y in range(yt, yb + 1):
            tube_set.add((x, y))

    for (x, y) in tube_set:
        yt, yb = tube_cols[x]
        if y == yt or y == yb or (x == 16 and y in (6, 8)):
            px(img, x, y, PAL["navy"][0])
        else:
            frac = (y - yt) / max(1.0, float(yb - yt))
            if frac <= 0.28:
                col = PAL["white"][2] if (x in (13, 14) and y == yt + 1) else PAL["navy"][5]
            elif frac <= 0.52:
                col = PAL["navy"][4]
            elif frac <= 0.75:
                col = PAL["navy"][3] if (x + y) % 2 == 0 else PAL["ink"][2]
            else:
                col = PAL["navy"][2]
            px(img, x, y, col)

    # Part B: Wide 5-lobed bluebell mouth opening forward-left (x=2..13, y=1..15)
    bell_rows = {
        1: (7, 9),
        2: (5, 11),
        3: (4, 12),
        4: (3, 13),
        5: (2, 13),
        6: (2, 13),
        7: (3, 13),
        8: (3, 13),
        9: (3, 13),
        10: (3, 13),
        11: (3, 12),
        12: (4, 12),
        13: (5, 11),
        14: (7, 11),
        15: (8, 10),
    }
    bell_set = set()
    for y, (xl, xr) in bell_rows.items():
        for x in range(xl, xr + 1):
            bell_set.add((x, y))

    for (x, y) in bell_set:
        is_rim = any((nx, ny) not in bell_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_rim:
            # Crisp dark separation on near-right flared petal edge over the tube
            if x >= 12 and (x + 1, y) in tube_set:
                px(img, x, y, PAL["navy"][1])
            else:
                px(img, x, y, PAL["navy"][0])
            continue

        # Elliptical distance into the deep trumpet throat centered at (8.2, 8.2)
        d_throat = math.hypot((x - 8.3) / 3.4, (y - 8.2) / 4.2)

        if d_throat < 0.36:
            col = PAL["navy"][0] if x >= 8 else PAL["ink"][0]
        elif d_throat < 0.62:
            col = PAL["navy"][1] if (x + y) % 2 == 0 else PAL["ink"][1]
        elif d_throat < 0.86:
            col = PAL["navy"][2] if y >= 8 else PAL["ink"][2]
        else:
            # Flared recurved bluebell petal face lit from top-left
            if y <= 3 or (x <= 4 and y <= 7):
                col = PAL["white"][3] if (y == 2 and 7 <= x <= 9) else PAL["navy"][5]
            elif x <= 5 and y == 5:
                col = PAL["white"][2]
            elif x >= 11 and 5 <= y <= 9:
                col = PAL["navy"][5] if y <= 7 else PAL["navy"][4]
            elif y >= 13:
                col = PAL["navy"][3] if y == 14 else PAL["navy"][4]
            else:
                col = PAL["navy"][4] if (x + y) % 3 != 0 else PAL["navy"][3]
        px(img, x, y, col)

    # Extra lavender specular petal highlights on the recurved bluebell lobes
    px(img, 3, 5, PAL["white"][3])
    px(img, 4, 4, PAL["white"][2])
    px(img, 8, 2, PAL["white"][3])
    px(img, 12, 6, PAL["white"][2])
    px(img, 4, 10, PAL["navy"][5])
    px(img, 9, 14, PAL["navy"][4])

    # Golden flower stamens glowing inside the dark violet trumpet throat
    px(img, 9, 8, PAL["yellow"][2])
    px(img, 8, 8, PAL["yellow"][3])
    px(img, 8, 9, PAL["yellow"][3])
    px(img, 7, 7, PAL["yellow"][5])
    px(img, 6, 8, PAL["yellow"][5])
    px(img, 7, 10, PAL["yellow"][4])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-acorn-pram": make_acorn_pram(),
        "fa-leaf-rocker": make_leaf_rocker(),
        "fa-bluebell-gramophone": make_bluebell_gramophone(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()