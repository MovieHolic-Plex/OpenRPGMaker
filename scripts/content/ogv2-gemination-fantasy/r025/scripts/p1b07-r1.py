import sys
import os
import math
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def validate_image(img, expected_w, expected_h, name):
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{name}: size mismatch {img.size} != {(expected_w, expected_h)}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_jammed_lock_wheels():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pv = PAL["pavement"]
    orng = PAL["orange"]

    # Contact shadow under squat iron stand
    fill_ellipse(img, 23.5, 28.5, 22.0, 2.3, ink[0])
    fill_ellipse(img, 23.5, 28.0, 20.5, 1.8, pv[0])

    # Squat iron base plate: top plane y=23..25, front face y=26..29
    for y in range(23, 26):
        inset = 25 - y
        for x in range(2 + inset, 46 - inset):
            if y == 23 or x == 2 + inset or x == 45 - inset:
                put(img, x, y, st[0])
            elif y == 24:
                put(img, x, y, st[3] if x < 36 else st[2])
            else:
                put(img, x, y, st[2])

    for y in range(26, 30):
        for x in range(2, 46):
            if y == 29 or x == 2 or x == 45:
                put(img, x, y, st[0])
            elif y == 26:
                put(img, x, y, st[4] if x < 32 else st[3])
            elif y == 27:
                put(img, x, y, st[2] if x < 35 else st[1])
            else:
                put(img, x, y, st[1])

    # Rivets on iron base
    for bx in (5, 14, 24, 33, 42):
        put(img, bx, 24, st[5])
        put(img, bx + 1, 24, st[1])
        put(img, bx, 27, st[4])
        put(img, bx, 28, st[0])

    # Recessed slot beneath brass drums
    fill_rect(img, 8, 24, 39, 25, st[0])
    fill_rect(img, 9, 25, 38, 25, ink[0])

    # Left iron axle pillar: top plane y=10..13, front face y=14..25
    for y in range(10, 14):
        for x in range(3, 8):
            if y == 10 or x == 3 or x == 7:
                put(img, x, y, st[0])
            elif y == 11:
                put(img, x, y, st[5] if x < 6 else st[4])
            elif y == 12:
                put(img, x, y, st[4])
            else:
                put(img, x, y, st[2])

    for y in range(14, 26):
        for x in range(3, 8):
            if x == 3 or x == 7 or y == 25:
                put(img, x, y, st[0])
            elif y == 14:
                put(img, x, y, st[5])
            elif x == 4:
                put(img, x, y, st[3])
            elif x == 5:
                put(img, x, y, st[2])
            else:
                put(img, x, y, st[1])

    # Left protruding axle end cap
    for y in range(14, 20):
        for x in range(1, 4):
            if x == 1 or y in (14, 19):
                put(img, x, y, st[0])
            elif y == 15:
                put(img, x, y, st[4])
            else:
                put(img, x, y, st[2])

    # Right iron axle pillar: top plane y=10..13, front face y=14..25
    for y in range(10, 14):
        for x in range(40, 45):
            if y == 10 or x == 40 or x == 44:
                put(img, x, y, st[0])
            elif y == 11:
                put(img, x, y, st[4])
            elif y == 12:
                put(img, x, y, st[3])
            else:
                put(img, x, y, st[1])

    for y in range(14, 26):
        for x in range(40, 45):
            if x == 40 or x == 44 or y == 25:
                put(img, x, y, st[0])
            elif y == 14:
                put(img, x, y, st[4])
            elif x == 41:
                put(img, x, y, st[3])
            elif x == 42:
                put(img, x, y, st[2])
            else:
                put(img, x, y, st[1])

    # Right protruding axle end cap
    for y in range(14, 20):
        for x in range(44, 47):
            if x == 46 or y in (14, 19):
                put(img, x, y, st[0])
            elif y == 15:
                put(img, x, y, st[3])
            else:
                put(img, x, y, st[1])

    # Central horizontal iron axle shaft
    for y in range(13, 20):
        for x in range(7, 41):
            if y in (13, 19):
                put(img, x, y, st[0])
            elif y == 14:
                put(img, x, y, st[5])
            elif y == 15:
                put(img, x, y, st[3])
            elif y in (16, 17):
                put(img, x, y, st[2])
            else:
                put(img, x, y, st[1])

    # Three thick brass drums sitting side by side (middle drum jammed 1px off-kilter)
    drums = [
        (9, 17, "circle", 0),
        (19, 28, "triangle", 1),
        (30, 38, "square", 0),
    ]

    for x0, x1, symbol, y_off in drums:
        top_y = 3 + y_off
        bot_y = 24 + y_off
        for y in range(top_y, bot_y + 1):
            row_x0 = x0 + (1 if y in (top_y, bot_y) else 0)
            row_x1 = x1 - (1 if y in (top_y, bot_y) else 0)

            for x in range(row_x0, row_x1 + 1):
                if y == top_y or y == bot_y or x == row_x0 or x == row_x1:
                    put(img, x, y, yl[0])
                    continue

                rel_y = y - top_y
                is_left_rim = (x == x0 + 1)
                is_right_rim = (x == x1 - 1)

                if rel_y <= 2:
                    col = yl[4]
                elif rel_y <= 5:
                    col = yl[5] if x < (x0 + x1) // 2 + 2 else yl[4]
                elif rel_y <= 8:
                    col = yl[5] if rel_y == 6 else yl[4]
                elif rel_y <= 14:
                    col = yl[3]
                elif rel_y <= 18:
                    col = yl[2]
                else:
                    col = yl[1]

                if is_left_rim and rel_y in range(2, 16):
                    col = yl[5] if rel_y <= 7 else yl[4]
                elif is_right_rim:
                    col = yl[2] if rel_y <= 8 else yl[1]

                # Top curved plane ratchet grooves
                if rel_y in (2, 4) and (x0 + 2 <= x <= x1 - 2):
                    col = yl[2] if rel_y == 2 else yl[3]
                if rel_y == 3 and (x0 + 2 <= x <= x1 - 2):
                    col = yl[5]

                put(img, x, y, col)

        cx = (x0 + x1) // 2
        fy = top_y + 13

        if symbol == "circle":
            for sy in range(fy - 3, fy + 4):
                for sx in range(cx - 3, cx + 4):
                    d2 = (sx - cx) ** 2 + (sy - fy) ** 2
                    if d2 <= 6:
                        if sy <= fy - 1 or sx <= cx - 1:
                            put(img, sx, sy, yl[0])
                        else:
                            put(img, sx, sy, orng[1])
                    elif 6 < d2 <= 10:
                        if sy > fy or sx > cx:
                            put(img, sx, sy, yl[5])
                        else:
                            put(img, sx, sy, yl[1])
            put(img, cx, fy, ink[0])
            put(img, cx - 1, fy, ink[0])
            put(img, cx, fy - 1, ink[0])

        elif symbol == "triangle":
            for dy in range(-4, 4):
                sy = fy + dy
                half_w = (dy + 4) // 2
                for dx in range(-half_w, half_w + 1):
                    sx = cx + dx
                    if dy == -4 or dx == -half_w or dy == -3:
                        put(img, sx, sy, yl[0])
                    elif dy == 3:
                        put(img, sx, sy, orng[1])
                    else:
                        put(img, sx, sy, ink[0] if dx <= 0 else yl[0])
                if dy == 3:
                    for dx in range(-half_w, half_w + 2):
                        put(img, cx + dx, sy + 1, yl[5])
                else:
                    put(img, cx + half_w + 1, sy, yl[4])

        elif symbol == "square":
            for sy in range(fy - 3, fy + 4):
                for sx in range(cx - 3, cx + 4):
                    if sy == fy - 3 or sx == cx - 3:
                        put(img, sx, sy, yl[0])
                    elif sy == fy + 3 or sx == cx + 3:
                        put(img, sx, sy, yl[5] if sy == fy + 3 else yl[4])
                    else:
                        if sy <= fy - 1 or sx <= cx - 1:
                            put(img, sx, sy, ink[0])
                        elif sy == fy + 2 or sx == cx + 2:
                            put(img, sx, sy, orng[1])
                        else:
                            put(img, sx, sy, yl[0])

    # Wedged iron locking pawl jammed between second and third brass drums
    fill_rect(img, 28, 9, 29, 15, st[0])
    put(img, 28, 10, st[5])
    put(img, 29, 10, st[4])
    put(img, 28, 11, st[4])
    put(img, 29, 11, st[2])
    put(img, 28, 12, st[3])
    put(img, 28, 13, st[2])
    put(img, 29, 13, st[1])

    for x in (18, 29):
        put(img, x, 21, st[3])
        put(img, x, 22, st[1])
        put(img, x, 23, st[0])

    return img


def draw_fallen_shield_sprout():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = PAL["steel"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    orng = PAL["orange"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    sl = PAL["soil"]

    # Ground contact shadow
    fill_ellipse(img, 15.5, 11.2, 14.2, 3.8, ink[0])
    fill_ellipse(img, 15.5, 10.8, 13.5, 3.3, sl[0])

    cx, cy = 15.5, 8.8
    rx, ry = 13.2, 4.6

    # Front vertical iron rim thickness
    for y in range(4, 16):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy_bot = (y - (cy + 1.5)) / ry
            if dx * dx + dy_bot * dy_bot <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - cx) / rx
                    ndy = (ny - (cy + 1.5)) / ry
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, st[0])
                else:
                    if x < 10:
                        put(img, x, y, st[3])
                    elif x < 20:
                        put(img, x, y, st[2])
                    else:
                        put(img, x, y, st[1])

    # Convex top shield plane: iron outer band + curved wooden planks
    for y in range(3, 14):
        for x in range(2, 30):
            dx = (x - cx) / 12.6
            dy = (y - cy) / 4.3
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.72:
                    is_outer = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if ((nx - cx) / 12.6) ** 2 + ((ny - cy) / 4.3) ** 2 > 1.0:
                            is_outer = True
                            break
                    if is_outer and y <= cy + 1:
                        put(img, x, y, st[0])
                    elif dx + dy < -0.4:
                        put(img, x, y, st[5])
                    elif dx + dy < 0.3:
                        put(img, x, y, st[4])
                    else:
                        put(img, x, y, st[2])
                else:
                    light = -dx * 0.65 - dy * 0.75
                    if light > 0.32:
                        col = wd[5]
                    elif light > 0.0:
                        col = wd[4]
                    elif light > -0.35:
                        col = wd[3]
                    else:
                        col = wd[2]
                    if y in (7, 10) and abs(x - 15) > 5:
                        col = wd[2] if light > 0 else wd[1]
                    if r2 >= 0.60:
                        col = wd[1] if (dx > 0 or dy > 0) else wd[3]
                    put(img, x, y, col)

    # Rim rivets
    for rx_pos, ry_pos in ((5, 8), (9, 5), (22, 5), (26, 8), (8, 12), (23, 12)):
        put(img, rx_pos, ry_pos, st[6] if rx_pos < 16 else st[4])

    # Central convex bronze boss
    bcx, bcy = 15.5, 8.2
    brx, bry = 5.2, 2.7
    for y in range(5, 12):
        for x in range(10, 22):
            dx = (x - bcx) / brx
            dy = (y - bcy) / bry
            if dx * dx + dy * dy <= 1.0:
                is_boss_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - bcx) / brx) ** 2 + ((ny - bcy) / bry) ** 2 > 1.0:
                        is_boss_edge = True
                        break
                if is_boss_edge:
                    put(img, x, y, yl[0])
                else:
                    light = -dx * 0.7 - dy * 0.8
                    if light > 0.45:
                        put(img, x, y, yl[5])
                    elif light > 0.15:
                        put(img, x, y, yl[4])
                    elif light > -0.2:
                        put(img, x, y, yl[3])
                    else:
                        put(img, x, y, orng[2])

    # Jagged split across bronze boss
    crack_pixels = [
        (12, 11), (13, 10), (14, 10), (14, 9), (15, 9), (15, 8),
        (16, 8), (16, 7), (17, 7), (17, 6), (18, 6),
    ]
    for qx, qy in crack_pixels:
        put(img, qx, qy, ink[0])
        put(img, qx + 1, qy, yl[0] if 11 <= qx <= 19 else wd[0])

    put(img, 16, 9, yl[5])
    put(img, 17, 8, yl[4])
    put(img, 13, 11, wd[5])

    # Sprout stem rising from boss gap
    put(img, 15, 8, fol[0])
    put(img, 15, 7, fol[2])
    put(img, 15, 6, fol[3])
    put(img, 16, 7, fol[1])

    # Left broad green leaf
    left_leaf_outline = [
        (7, 4), (8, 3), (9, 2), (10, 1), (11, 1), (12, 1), (13, 2), (14, 3), (14, 4),
        (14, 5), (13, 6), (12, 6), (11, 6), (10, 6), (9, 6), (8, 5), (6, 5), (6, 4),
    ]
    left_leaf_fill = {
        (10, 2): 6, (11, 2): 6, (12, 2): 5,
        (8, 4): 5, (9, 3): 6, (10, 3): 5, (11, 3): 5, (12, 3): 4, (13, 3): 4,
        (7, 5): 4, (9, 4): 4, (10, 4): 3, (11, 4): 3, (12, 4): 3, (13, 4): 4,
        (9, 5): 4, (10, 5): 4, (11, 5): 3, (12, 5): 2, (13, 5): 2,
    }
    for ox, oy in left_leaf_outline:
        put(img, ox, oy, fol[0])
    for (lx, ly), s_idx in left_leaf_fill.items():
        put(img, lx, ly, fol[s_idx])
    put(img, 13, 5, fol[5])
    put(img, 14, 5, fol[4])

    # Right broad green leaf arching outward
    right_leaf_outline = [
        (16, 5), (16, 4), (17, 3), (18, 2), (19, 1), (20, 1), (21, 1), (22, 2), (23, 2),
        (24, 3), (25, 4), (24, 5), (23, 6), (22, 6), (21, 6), (20, 6), (19, 6), (18, 6), (17, 6),
    ]
    right_leaf_fill = {
        (19, 2): 6, (20, 2): 6, (21, 2): 5,
        (18, 3): 5, (19, 3): 5, (20, 3): 5, (21, 3): 4, (22, 3): 4, (23, 3): 4,
        (17, 4): 5, (18, 4): 3, (19, 4): 3, (20, 4): 3, (21, 4): 4, (22, 4): 4, (23, 4): 3,
        (17, 5): 4, (18, 5): 4, (19, 5): 3, (20, 5): 2, (21, 5): 2, (22, 5): 2, (23, 5): 2,
    }
    for ox, oy in right_leaf_outline:
        put(img, ox, oy, fol[0])
    for (lx, ly), s_idx in right_leaf_fill.items():
        put(img, lx, ly, fol[s_idx])

    put(img, 14, 5, fol[4])
    put(img, 15, 5, fol[5])
    put(img, 16, 5, fol[4])

    # Soft cast shadow from leaves onto shield surface
    for sx, sy in ((9, 7), (10, 7), (11, 7), (19, 7), (20, 7), (21, 7), (22, 7)):
        px = img.getpixel((sx, sy))
        if px in wd:
            put(img, sx, sy, wd[1])
        elif px in yl or px in orng:
            put(img, sx, sy, yl[1])

    return img


def draw_cavern_mud_bubbles():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cha = PAL["cha"]
    fw = PAL["floorwood"]
    ink = PAL["ink"]
    crm = PAL["cream"]

    # Contact shadow under low ochre mud patch
    fill_ellipse(img, 15.5, 11.5, 14.5, 3.6, ink[0])
    fill_ellipse(img, 14.0, 11.2, 13.8, 3.2, cha[0])

    # Multi-lobed mud patch base
    lobes = [
        (15.5, 10.5, 13.5, 3.6),
        (8.0, 10.8, 6.8, 3.0),
        (23.0, 11.0, 6.8, 2.8),
        (14.5, 9.5, 9.5, 3.2),
    ]

    def in_mud(px, py):
        for lcx, lcy, lrx, lry in lobes:
            if ((px - lcx) / lrx) ** 2 + ((py - lcy) / lry) ** 2 <= 1.0:
                return True
        return False

    for y in range(5, 15):
        for x in range(1, 31):
            if in_mud(x, y):
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not in_mud(nx, ny):
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, cha[0])
                else:
                    if y <= 8:
                        put(img, x, y, fw[4] if x < 18 else cha[5])
                    elif y <= 10:
                        put(img, x, y, cha[5] if x < 15 else cha[4])
                    elif y == 11:
                        put(img, x, y, cha[4] if x < 12 else cha[3])
                    elif y == 12:
                        put(img, x, y, cha[2])
                    else:
                        put(img, x, y, cha[1])

    for rx_p, ry_p in ((4, 10), (5, 10), (26, 10), (27, 11), (19, 12), (20, 12)):
        put(img, rx_p, ry_p, cha[6])

    # Left medium intact smooth clay bubble
    b1_cx, b1_cy, b1_rx, b1_ry = 7.0, 8.8, 4.2, 3.6
    for y in range(5, 13):
        for x in range(2, 12):
            dx = (x - b1_cx) / b1_rx
            dy = (y - b1_cy) / b1_ry
            if dx * dx + dy * dy <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - b1_cx) / b1_rx) ** 2 + ((ny - b1_cy) / b1_ry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, cha[0] if y <= 10 else cha[1])
                else:
                    light = -dx * 0.65 - dy * 0.75
                    if light > 0.45:
                        put(img, x, y, cha[7])
                    elif light > 0.15:
                        put(img, x, y, cha[6])
                    elif light > -0.15:
                        put(img, x, y, fw[4])
                    elif light > -0.45:
                        put(img, x, y, cha[4])
                    else:
                        put(img, x, y, cha[2])
    put(img, 5, 7, crm[6])
    put(img, 6, 7, cha[7])

    # Right smaller intact smooth clay bubble
    b2_cx, b2_cy, b2_rx, b2_ry = 24.5, 9.2, 3.6, 3.1
    for y in range(6, 13):
        for x in range(20, 29):
            dx = (x - b2_cx) / b2_rx
            dy = (y - b2_cy) / b2_ry
            if dx * dx + dy * dy <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - b2_cx) / b2_rx) ** 2 + ((ny - b2_cy) / b2_ry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, cha[0] if y <= 10 else cha[1])
                else:
                    light = -dx * 0.65 - dy * 0.75
                    if light > 0.42:
                        put(img, x, y, cha[7])
                    elif light > 0.10:
                        put(img, x, y, cha[6])
                    elif light > -0.20:
                        put(img, x, y, fw[4])
                    else:
                        put(img, x, y, cha[3])
    put(img, 23, 8, crm[6])

    # Largest center clay bubble ruptured into a thick-walled ragged cup
    c_cx, c_cy = 16.0, 7.5
    c_rx, c_ry = 6.2, 4.8

    for y in range(2, 13):
        for x in range(10, 23):
            dx = (x - c_cx) / c_rx
            dy = (y - c_cy) / c_ry
            if dx * dx + dy * dy <= 1.0:
                if y == 2 and x in (13, 16, 17, 19):
                    continue
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - c_cx) / c_rx) ** 2 + ((ny - c_cy) / c_ry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, cha[0] if y <= 11 else cha[1])
                else:
                    if x <= 13:
                        col = cha[6] if y <= 8 else cha[5]
                    elif x <= 16:
                        col = fw[4] if y <= 9 else cha[4]
                    elif x <= 19:
                        col = cha[4] if y <= 9 else cha[3]
                    else:
                        col = cha[3] if y <= 8 else cha[2]
                    if y >= 11:
                        col = cha[2] if x <= 16 else cha[1]
                    put(img, x, y, col)

    # Hollow crater cavity on top plane of burst clay cup
    inner_cup = [
        (13, 4), (14, 4), (15, 4), (16, 3), (17, 4), (18, 4), (19, 4),
        (12, 5), (13, 5), (14, 5), (15, 5), (16, 5), (17, 5), (18, 5), (19, 5), (20, 5),
        (13, 6), (14, 6), (15, 6), (16, 6), (17, 6), (18, 6), (19, 6),
        (15, 7), (16, 7), (17, 7),
    ]

    for ix, iy in inner_cup:
        if iy == 6 and 15 <= ix <= 17:
            put(img, ix, iy, ink[0])
        elif iy <= 4 or ix <= 14:
            put(img, ix, iy, cha[0] if ix <= 15 else cha[1])
        elif ix >= 18:
            put(img, ix, iy, cha[3] if iy == 5 else cha[2])
        else:
            put(img, ix, iy, cha[1])

    # Thick ragged rear rim teeth
    for rx_p, ry_p in ((12, 3), (14, 3), (15, 3), (18, 3), (20, 4)):
        put(img, rx_p, ry_p, cha[6])
    for rx_p, ry_p in ((12, 2), (14, 2), (15, 2), (18, 2), (20, 3)):
        put(img, rx_p, ry_p, cha[0])

    # Ragged front V-notch and thick clay lip highlights
    put(img, 16, 7, cha[0])
    put(img, 16, 8, cha[0])
    put(img, 16, 9, cha[1])

    front_lip_bright = [
        (11, 5), (11, 6), (12, 6), (13, 7), (14, 7), (15, 8),
        (17, 8), (18, 7), (19, 7), (20, 6),
    ]
    for lx, ly in front_lip_bright:
        put(img, lx, ly, cha[7] if lx <= 15 else cha[6])

    for lx, ly in ((12, 7), (13, 8), (14, 8), (15, 9), (17, 9), (18, 8), (19, 8)):
        put(img, lx, ly, cha[6] if lx <= 15 else fw[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-jammed-lock-wheels", 48, 32, draw_jammed_lock_wheels()),
        ("fa-fallen-shield-sprout", 32, 16, draw_fallen_shield_sprout()),
        ("fa-cavern-mud-bubbles", 32, 16, draw_cavern_mud_bubbles()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_image(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()