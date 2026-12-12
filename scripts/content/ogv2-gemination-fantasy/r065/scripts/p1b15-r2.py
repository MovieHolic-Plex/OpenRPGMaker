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


def hex_to_rgb(h):
    s = h[1:] if h[0] == "#" else h
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


PALETTE_RGBA = {}
VALID_RGB = {}
for _ramp_name in PALETTE:
    _rgba_list = []
    for _hex_code in PALETTE[_ramp_name]:
        _rgb = hex_to_rgb(_hex_code)
        _rgba_list = _rgba_list + [(_rgb[0], _rgb[1], _rgb[2], 255)]
        VALID_RGB[_rgb] = True
    PALETTE_RGBA[_ramp_name] = _rgba_list


def col(ramp, idx):
    return PALETTE_RGBA[ramp][idx]


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    draw = ImageDraw.Draw(img)
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(img, x, y0, y1, color):
    draw = ImageDraw.Draw(img)
    draw.line([(x, y0), (x, y1)], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError("Invalid image mode for " + sprite_id)
    if img.size != expected_size:
        raise ValueError("Invalid image size for " + sprite_id)
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a != 0 and a != 255:
                raise ValueError("Non-binary alpha in " + sprite_id)
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError("Off-palette RGB in " + sprite_id)


def draw_clay_neck(img, cx, y_rim, y_base):
    shaft_shades = [
        col("cha", 0),
        col("cha", 5),
        col("cha", 6),
        col("cha", 5),
        col("cha", 4),
        col("cha", 2),
        col("cha", 0),
    ]
    for y in range(y_rim + 4, y_base + 1):
        for i in range(7):
            dx = i - 3
            shade = shaft_shades[i]
            if y == y_rim + 4 and -2 <= dx <= 2:
                shade = col("cha", 3) if dx <= 0 else col("cha", 1)
            px(img, cx + dx, y, shade)

    for i in range(7):
        dx = i - 3
        drop = 1 if -1 <= dx <= 1 else 0
        yb = y_base + drop
        if dx == -3 or dx == 3:
            px(img, cx + dx, yb, col("cha", 1))
        else:
            glaze_idx = 4 if dx < 0 else (3 if dx == 0 else 2)
            px(img, cx + dx, yb, col("cha", 2 if dx > 0 else 4))
            px(img, cx + dx, yb + 1, col("blue", glaze_idx))

    r0 = [
        col("cha", 0),
        col("cha", 5),
        col("cha", 6),
        col("cha", 5),
        col("cha", 4),
        col("cha", 3),
        col("cha", 0),
    ]
    for i in range(7):
        px(img, cx + i - 3, y_rim, r0[i])

    r1 = [
        col("cha", 0),
        col("cha", 6),
        col("cha", 0),
        col("cha", 0),
        col("cha", 0),
        col("cha", 1),
        col("cha", 1),
        col("cha", 3),
        col("cha", 0),
    ]
    for i in range(9):
        px(img, cx + i - 4, y_rim + 1, r1[i])

    r2 = [
        col("cha", 0),
        col("cha", 7),
        col("cha", 0),
        col("cha", 0),
        col("cha", 1),
        col("cha", 4),
        col("cha", 5),
        col("cha", 2),
        col("cha", 0),
    ]
    for i in range(9):
        px(img, cx + i - 4, y_rim + 2, r2[i])

    r3 = [
        col("cha", 0),
        col("cha", 7),
        col("cha", 6),
        col("cha", 5),
        col("cha", 4),
        col("cha", 2),
        col("cha", 0),
    ]
    for i in range(7):
        px(img, cx + i - 3, y_rim + 3, r3[i])


def build_singing_jug():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contact shadow
    hline(img, 7, 20, 30, col("pavement", 0))
    hline(img, 9, 18, 30, col("ink", 0))
    hline(img, 5, 22, 29, col("pavement", 0))
    hline(img, 7, 20, 29, col("ink", 0))

    # Unglazed clay foot ring
    hline(img, 8, 19, 29, col("cha", 0))
    px(img, 6, 28, col("cha", 0))
    px(img, 7, 28, col("cha", 5))
    hline(img, 8, 10, 28, col("cha", 6))
    hline(img, 11, 14, 28, col("cha", 4))
    hline(img, 15, 18, 28, col("cha", 3))
    hline(img, 19, 20, 28, col("cha", 2))
    px(img, 21, 28, col("cha", 0))

    # Thick clay loop handle bridging tallest neck and right shoulder
    handle_spans = [
        (4, 23, 28),
        (5, 23, 29),
        (6, 23, 30),
        (7, 27, 30),
        (8, 27, 30),
        (9, 27, 30),
        (10, 27, 30),
        (11, 27, 30),
        (12, 26, 30),
        (13, 25, 29),
        (14, 24, 29),
        (15, 23, 28),
        (16, 23, 26),
    ]
    handle_mask = {}
    for i in range(len(handle_spans)):
        hy, hx0, hx1 = handle_spans[i]
        for hx in range(hx0, hx1 + 1):
            handle_mask[(hx, hy)] = True

    for (x, y) in handle_mask:
        is_edge = (
            ((x - 1, y) not in handle_mask)
            or ((x + 1, y) not in handle_mask)
            or ((x, y - 1) not in handle_mask)
            or ((x, y + 1) not in handle_mask)
        )
        if is_edge:
            px(img, x, y, col("cha", 0))
        else:
            if y <= 6:
                px(img, x, y, col("cha", 6) if x <= 27 else col("cha", 5))
            elif y <= 11:
                px(img, x, y, col("cha", 6) if x == 28 else col("cha", 4))
            else:
                px(img, x, y, col("cha", 4) if (x <= 27 and y <= 13) else col("cha", 2))

    px(img, 25, 5, col("cha", 7))
    px(img, 26, 5, col("cha", 7))
    px(img, 27, 5, col("cha", 6))

    # Broad blue-glazed ceramic belly
    belly_spans = [
        (12, 8, 19),
        (13, 5, 22),
        (14, 4, 23),
        (15, 3, 24),
        (16, 2, 25),
        (17, 2, 25),
        (18, 2, 25),
        (19, 2, 25),
        (20, 2, 25),
        (21, 2, 25),
        (22, 2, 25),
        (23, 3, 24),
        (24, 3, 24),
        (25, 4, 23),
        (26, 5, 22),
        (27, 7, 20),
    ]
    belly_mask = {}
    for i in range(len(belly_spans)):
        by, bx0, bx1 = belly_spans[i]
        for bx in range(bx0, bx1 + 1):
            belly_mask[(bx, by)] = True

    for (x, y) in belly_mask:
        is_outline = (
            ((x - 1, y) not in belly_mask)
            or ((x + 1, y) not in belly_mask)
            or ((x, y - 1) not in belly_mask)
            or ((x, y + 1) not in belly_mask)
        )
        if is_outline:
            px(img, x, y, col("blue", 0))
            continue

        dx = (x - 8.0) / 1.1
        dy = (y - 16.0) * 1.15
        dist = math.sqrt(dx * dx + dy * dy)

        if dist < 2.2:
            c = col("coolwhite", 5)
        elif dist < 4.8:
            c = col("blue", 5)
        elif dist < 8.5 or (y <= 16 and x <= 17):
            c = col("blue", 4)
        elif dist < 12.2:
            c = col("blue", 3)
        elif dist < 15.2:
            c = col("blue", 2)
        else:
            if x >= 22 and 21 <= y <= 24 and (x + 1, y) in belly_mask:
                c = col("blue", 2)
            else:
                c = col("blue", 1)
        px(img, x, y, c)

    # Incised horizontal glaze band across belly equator
    for x in range(4, 24):
        if x <= 11:
            px(img, x, 20, col("blue", 2))
            px(img, x, 21, col("blue", 5) if x <= 8 else col("blue", 4))
        elif x <= 18:
            px(img, x, 20, col("blue", 1))
            px(img, x, 21, col("blue", 3))
        else:
            px(img, x, 20, col("blue", 1))
            px(img, x, 21, col("blue", 2))

    # Lower handle root junction on right shoulder
    px(img, 24, 15, col("cha", 3))
    px(img, 25, 15, col("cha", 3))
    px(img, 24, 16, col("cha", 1))
    px(img, 25, 16, col("cha", 0))

    # Three broad clay necks of staggered heights (back-to-front)
    draw_clay_neck(img, 13, 5, 13)
    draw_clay_neck(img, 20, 1, 14)
    px(img, 23, 5, col("cha", 4))
    px(img, 24, 5, col("cha", 6))
    px(img, 23, 6, col("cha", 2))
    px(img, 24, 6, col("cha", 3))
    draw_clay_neck(img, 6, 9, 15)

    return img


def footstool_front_seam_y(x):
    if x <= 8:
        return 8
    if x <= 17:
        return 9
    return 10


FOOTSTOOL_TOP_EDGE_Y = {
    2: 8, 3: 8, 4: 7, 5: 7, 6: 6, 7: 6, 8: 5, 9: 5,
    10: 4, 11: 4, 12: 3, 13: 3, 14: 2, 15: 2, 16: 2,
    17: 3, 18: 3, 19: 3, 20: 4, 21: 4, 22: 5, 23: 6,
    24: 7, 25: 8, 26: 9,
}


def build_pie_slice_footrest():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadow
    hline(img, 12, 27, 15, col("pavement", 0))
    hline(img, 14, 25, 15, col("ink", 0))
    hline(img, 3, 29, 14, col("pavement", 0))
    hline(img, 5, 27, 14, col("ink", 0))
    hline(img, 2, 10, 13, col("pavement", 0))

    # Small darkwood bun feet
    px(img, 3, 12, col("darkwood", 0))
    px(img, 4, 12, col("darkwood", 4))
    px(img, 5, 12, col("darkwood", 2))
    hline(img, 3, 5, 13, col("darkwood", 0))

    px(img, 15, 14, col("darkwood", 0))
    px(img, 16, 14, col("darkwood", 5))
    px(img, 17, 14, col("darkwood", 3))
    px(img, 18, 14, col("darkwood", 0))
    hline(img, 15, 18, 15, col("darkwood", 0))

    px(img, 25, 13, col("darkwood", 0))
    px(img, 26, 13, col("darkwood", 4))
    px(img, 27, 13, col("darkwood", 2))
    px(img, 28, 13, col("darkwood", 0))
    hline(img, 25, 28, 14, col("darkwood", 0))

    # Deep cherry-red upholstered front side panel
    for x in range(2, 27):
        yf = footstool_front_seam_y(x)
        yb = yf + 4
        if x == 2:
            vline(img, x, yf, yb, col("maple", 0))
            continue
        for dy in range(1, 5):
            y = yf + dy
            if dy == 4:
                px(img, x, y, col("maple", 0))
            elif dy == 1:
                px(img, x, y, col("maple", 2) if x <= 8 else col("maple", 1))
            else:
                if x == 8 or x == 14 or x == 20:
                    px(img, x, y, col("maple", 1))
                elif (x == 9 or x == 15 or x == 21) and dy == 2:
                    px(img, x, y, col("red", 3))
                elif x <= 9:
                    px(img, x, y, col("maple", 4) if dy == 2 else col("maple", 3))
                elif x <= 19:
                    px(img, x, y, col("maple", 3) if dy == 2 else col("maple", 2))
                else:
                    px(img, x, y, col("maple", 2) if dy == 2 else col("maple", 1))

    vline(img, 27, 10, 12, col("maple", 1))
    px(img, 27, 13, col("maple", 0))
    vline(img, 28, 10, 12, col("maple", 0))

    # Tan padded lattice top plane
    for x in range(2, 27):
        yt = FOOTSTOOL_TOP_EDGE_Y[x] if x in FOOTSTOOL_TOP_EDGE_Y else 9
        yf = footstool_front_seam_y(x)
        for y in range(yt, yf + 1):
            if x <= 14 and y == yt:
                px(img, x, y, col("cedar", 0))
                continue
            if x <= 14 and y == yt + 1 and y < yf:
                px(img, x, y, col("cedar", 6) if x <= 10 else col("cedar", 5))
                continue
            if y == yf:
                if x == 2:
                    px(img, x, y, col("cedar", 0))
                elif x <= 15:
                    px(img, x, y, col("cedar", 6) if x <= 9 else col("cedar", 5))
                else:
                    px(img, x, y, col("cedar", 4))
                continue

            u = (x + 2 * y) % 5
            v = (x - 2 * y + 2) % 5
            on_u = (u == 0 or u == 1)
            on_v = (v == 0 or v == 1)

            if on_u and on_v:
                px(img, x, y, col("cedar", 5) if (u == 0 and v == 0) else col("cedar", 4))
            elif on_u:
                if u == 0:
                    px(img, x, y, col("cedar", 6) if x <= 16 else col("cedar", 5))
                else:
                    px(img, x, y, col("cedar", 4) if v != 2 else col("cedar", 3))
            elif on_v:
                if v == 0:
                    px(img, x, y, col("cedar", 5) if x <= 18 else col("cedar", 4))
                else:
                    px(img, x, y, col("cedar", 3))
            else:
                px(img, x, y, col("maple", 1) if (u == 2 or v == 2) else col("maple", 3))

    # Thick scalloped bolster along the curved back edge
    lobes = [
        (14.5, 2.2, 2.5, 1.9),
        (18.2, 2.6, 2.6, 2.0),
        (21.8, 3.9, 2.6, 2.1),
        (25.0, 5.9, 2.6, 2.3),
        (27.2, 9.0, 2.4, 2.9),
    ]

    bolster_owner = {}
    for idx in range(len(lobes)):
        lx, ly, rx, ry = lobes[idx]
        for y in range(0, 14):
            for x in range(11, 31):
                norm = ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2
                if norm <= 1.0:
                    bolster_owner[(x, y)] = idx

    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for (x, y) in bolster_owner:
        idx = bolster_owner[(x, y)]
        lx, ly, rx, ry = lobes[idx]
        is_outer = False
        is_inner_seam = False
        for k in range(4):
            nx = x + neighbors[k][0]
            ny = y + neighbors[k][1]
            if (nx, ny) not in bolster_owner:
                rgba = img.getpixel((nx, ny)) if (0 <= nx < 32 and 0 <= ny < 16) else (0, 0, 0, 0)
                if rgba[3] == 0 or ny >= 13:
                    is_outer = True
                else:
                    is_inner_seam = True

        if is_outer:
            px(img, x, y, col("cedar", 0))
            continue

        if idx > 0:
            plx, ply, prx, pry = lobes[idx - 1]
            prev_norm = ((x - plx) / prx) ** 2 + ((y - ply) / pry) ** 2
            cur_norm = ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2
            if prev_norm <= 1.0 and cur_norm > 0.62:
                px(img, x, y, col("cedar", 2) if y < ly + 1 else col("cedar", 1))
                continue

        if is_inner_seam and (x > lx - 0.5 and y > ly + 0.3):
            px(img, x, y, col("cedar", 2))
            continue

        ddx = (x - (lx - 0.8)) / rx
        ddy = (y - (ly - 0.7)) / ry
        ldist = math.sqrt(ddx * ddx + ddy * ddy)
        if ldist < 0.42:
            px(img, x, y, col("cream", 5))
        elif ldist < 0.78:
            px(img, x, y, col("cedar", 6))
        elif ldist < 1.12:
            px(img, x, y, col("cedar", 5))
        elif ldist < 1.45:
            px(img, x, y, col("cedar", 4))
        else:
            px(img, x, y, col("cedar", 3) if y <= 9 else col("cedar", 2))

    return img


def draw_squat_mug(img, x0, beer_ramp, foam_tint):
    # Carved circular recess rim in wooden paddle blade
    px(img, x0 - 1, 16, col("floorwood", 1))
    px(img, x0 - 1, 17, col("floorwood", 0))
    px(img, x0 + 7, 16, col("floorwood", 1))
    px(img, x0 + 7, 17, col("floorwood", 0))
    hline(img, x0 + 1, x0 + 5, 18, col("wood", 0))
    hline(img, x0 + 1, x0 + 4, 19, col("floorwood", 5))
    px(img, x0 + 5, 19, col("floorwood", 4))

    # Chunky glass ear handle on right
    px(img, x0 + 7, 10, col("glass", 5))
    px(img, x0 + 8, 10, col("glass", 2))
    px(img, x0 + 8, 11, col("glass", 6))
    px(img, x0 + 8, 12, col("glass", 4))
    px(img, x0 + 8, 13, col("glass", 3))
    px(img, x0 + 8, 14, col("glass", 1))
    px(img, x0 + 7, 15, col("glass", 1))
    px(img, x0 + 8, 15, col("glass", 0))

    # Thick glass base seated in blade recess
    base_y16 = [
        col("glass", 1),
        col("glass", 6),
        col("glass", 5),
        col("glass", 4),
        col("glass", 3),
        col("glass", 2),
        col("glass", 0),
    ]
    base_y17 = [
        col("wood", 0),
        col("glass", 3),
        col("glass", 5),
        col("glass", 4),
        col("glass", 3),
        col("glass", 1),
        col("wood", 0),
    ]
    for dx in range(7):
        px(img, x0 + dx, 16, base_y16[dx])
        px(img, x0 + dx, 17, base_y17[dx])

    # Squat beer-filled glass body
    for y in range(10, 16):
        px(img, x0, y, col("glass", 1))
        if y <= 12:
            px(img, x0 + 1, y, col("coolwhite", 5))
        else:
            px(img, x0 + 1, y, col(beer_ramp, 5))
        px(img, x0 + 2, y, col(beer_ramp, 4))
        px(img, x0 + 3, y, col(beer_ramp, 3))
        px(img, x0 + 4, y, col(beer_ramp, 2))
        px(img, x0 + 5, y, col(beer_ramp, 1))
        px(img, x0 + 6, y, col("glass", 0))

    if not foam_tint:
        px(img, x0 + 3, 12, col(beer_ramp, 5))
        px(img, x0 + 2, 14, col(beer_ramp, 5))

    # 3/4 Top-down elliptical glass rim and frothy foam crown
    f_hi = col("cream", 5) if foam_tint else col("cream", 6)
    f_mid = col("cream", 4) if foam_tint else col("cream", 5)
    f_lo = col("cream", 2) if foam_tint else col("cream", 3)

    px(img, x0 + 1, 6, col("glass", 3))
    px(img, x0 + 2, 6, f_hi)
    px(img, x0 + 3, 6, f_hi)
    px(img, x0 + 4, 6, f_mid)
    px(img, x0 + 5, 6, col("glass", 2))

    px(img, x0, 7, col("glass", 2))
    px(img, x0 + 1, 7, f_hi)
    px(img, x0 + 2, 7, f_hi)
    px(img, x0 + 3, 7, f_mid)
    px(img, x0 + 4, 7, f_mid)
    px(img, x0 + 5, 7, f_lo)
    px(img, x0 + 6, 7, col("glass", 1))

    px(img, x0, 8, col("glass", 1))
    px(img, x0 + 1, 8, col("coolwhite", 5))
    px(img, x0 + 2, 8, f_mid)
    px(img, x0 + 3, 8, f_mid)
    px(img, x0 + 4, 8, col("cream", 3))
    px(img, x0 + 5, 8, f_lo)
    px(img, x0 + 6, 8, col("glass", 0))

    px(img, x0, 9, col("glass", 1))
    px(img, x0 + 1, 9, col("coolwhite", 5))
    px(img, x0 + 2, 9, col("cream", 4))
    px(img, x0 + 3, 9, col("cream", 4))
    px(img, x0 + 4, 9, col("cream", 3))
    px(img, x0 + 5, 9, col("cream", 2))
    px(img, x0 + 6, 9, col("glass", 0))


def draw_block_foot(img, fx):
    px(img, fx, 23, col("wood", 0))
    hline(img, fx + 1, fx + 4, 23, col("wood", 5))
    px(img, fx + 5, 23, col("wood", 3))
    px(img, fx + 6, 23, col("wood", 0))

    for y in range(24, 29):
        px(img, fx, y, col("wood", 0))
        px(img, fx + 1, y, col("wood", 5) if y <= 26 else col("wood", 4))
        px(img, fx + 2, y, col("wood", 4))
        px(img, fx + 3, y, col("wood", 3) if y != 26 else col("wood", 2))
        px(img, fx + 4, y, col("wood", 3))
        px(img, fx + 5, y, col("wood", 1))
        if y <= 27:
            px(img, fx + 6, y, col("wood", 2) if y <= 25 else col("wood", 1))
            px(img, fx + 7, y, col("wood", 0))
        else:
            px(img, fx + 6, y, col("wood", 0))

    hline(img, fx, fx + 5, 29, col("wood", 0))


def build_beer_flight_paddle_stand():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Contact shadows under both block feet
    shadow_xs = [4, 24]
    for i in range(2):
        sx = shadow_xs[i]
        hline(img, sx + 1, sx + 8, 30, col("pavement", 0))
        hline(img, sx + 2, sx + 7, 30, col("ink", 0))
        hline(img, sx, sx + 9, 29, col("pavement", 0))
        hline(img, sx + 1, sx + 8, 29, col("ink", 0))

    # Back peek of transverse block feet behind paddle blade
    foot_xs = [5, 25]
    for i in range(2):
        fx = foot_xs[i]
        px(img, fx, 11, col("wood", 0))
        hline(img, fx + 1, fx + 4, 11, col("wood", 3))
        px(img, fx + 5, 11, col("wood", 0))

    # Broad wooden paddle blade top plane
    hline(img, 4, 33, 12, col("floorwood", 0))
    px(img, 3, 13, col("floorwood", 0))
    hline(img, 4, 33, 13, col("floorwood", 5))
    px(img, 34, 13, col("floorwood", 0))

    for y in range(14, 20):
        px(img, 2, y, col("floorwood", 0))
        px(img, 3, y, col("floorwood", 5))
        for x in range(4, 35):
            if (y == 15 and 8 <= x <= 28) or (y == 18 and 6 <= x <= 31):
                c = col("floorwood", 3) if ((x % 7) == 0 or (x % 7) == 1) else col("floorwood", 4)
            elif y == 14:
                c = col("floorwood", 5) if x <= 18 else col("floorwood", 4)
            else:
                c = col("floorwood", 4)
            px(img, x, y, c)
        px(img, 35, y, col("floorwood", 0))

    px(img, 3, 20, col("floorwood", 0))
    hline(img, 4, 24, 20, col("floorwood", 5))
    hline(img, 25, 33, 20, col("floorwood", 4))
    px(img, 34, 20, col("floorwood", 0))

    # Thick wooden handle projecting to the right
    hline(img, 35, 44, 14, col("floorwood", 0))
    hline(img, 35, 44, 15, col("floorwood", 5))
    px(img, 45, 15, col("floorwood", 0))

    for y in range(16, 18):
        for x in range(34, 46):
            c = col("floorwood", 4) if ((x + y) % 5) != 0 else col("floorwood", 3)
            px(img, x, y, c)
        px(img, 46, y, col("floorwood", 0))

    # Carved hanging hole near tip of handle
    px(img, 42, 16, col("wood", 0))
    px(img, 43, 16, col("floorwood", 1))
    px(img, 42, 17, col("floorwood", 1))
    px(img, 43, 17, col("wood", 0))

    hline(img, 35, 44, 18, col("floorwood", 5))
    px(img, 45, 18, col("floorwood", 0))

    # Front vertical thickness of handle
    hline(img, 35, 44, 19, col("floorwood", 2))
    px(img, 45, 19, col("floorwood", 1))
    px(img, 46, 18, col("floorwood", 0))
    px(img, 45, 20, col("wood", 0))
    hline(img, 35, 44, 20, col("floorwood", 1))
    hline(img, 35, 44, 21, col("wood", 0))

    # Front vertical thickness of broad paddle blade
    px(img, 2, 20, col("wood", 0))
    px(img, 2, 21, col("wood", 0))
    hline(img, 3, 19, 21, col("floorwood", 3))
    hline(img, 20, 34, 21, col("floorwood", 2))
    px(img, 35, 21, col("wood", 0))

    px(img, 2, 22, col("wood", 0))
    hline(img, 3, 19, 22, col("floorwood", 2))
    hline(img, 20, 34, 22, col("floorwood", 1))
    px(img, 35, 22, col("wood", 0))

    hline(img, 3, 34, 23, col("wood", 0))

    # Two block feet supporting the blade
    draw_block_foot(img, 5)
    draw_block_foot(img, 25)

    # Three squat tasting mugs seated in the paddle blade
    draw_squat_mug(img, 4, "yellow", False)
    draw_squat_mug(img, 15, "orange", False)
    draw_squat_mug(img, 26, "darkwood", True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output path argument")

    out_folder = pathlib.Path(sys.argv[1])
    os.makedirs(out_folder, exist_ok=True)

    sprites = [
        ("fa-tavern-singing-jug", (32, 32), build_singing_jug()),
        ("fa-pie-slice-footrest", (32, 16), build_pie_slice_footrest()),
        ("fa-beer-flight-paddle-stand", (48, 32), build_beer_flight_paddle_stand()),
    ]

    for i in range(len(sprites)):
        sprite_id, expected_size, img = sprites[i]
        validate_sprite(img, expected_size, sprite_id)
        img.save(out_folder / (sprite_id + ".png"), "PNG")


if __name__ == "__main__":
    main()