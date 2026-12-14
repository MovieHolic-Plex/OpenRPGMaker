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


R = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in R.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color, only_empty=False):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if not only_empty or img.getpixel((x, y))[3] == 0:
                    img.putpixel((x, y), color)


def stamp_rows(img, x0, y0, ramp, rows):
    for dy, row in enumerate(rows):
        for dx, idx in enumerate(row):
            if idx is not None:
                px(img, x0 + dx, y0 + dy, ramp[idx])


def draw_coronet_tulip_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    gold = R["yellow"]
    blue = R["blue"]
    soil = R["soil"]
    leaf = R["foliage"]

    # 1. Soft opaque contact shadow on floor
    fill_ellipse(img, 15.5, 28.2, 8.8, 2.2, R["pavement"][0])
    fill_ellipse(img, 15.5, 27.9, 6.8, 1.5, R["ink"][0])

    # 2. Gilded pedestal base ring & collar (y=23..28)
    foot_mask = set()
    for y in range(23, 29):
        for x in range(8, 24):
            in_base = ((x - 15.5) / 6.7) ** 2 + ((y - 26.3) / 2.1) ** 2 <= 1.0
            in_neck = ((x - 15.5) / 5.4) ** 2 + ((y - 24.4) / 1.5) ** 2 <= 1.0
            if in_base or in_neck:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        is_edge = any((x + dx, y + dy) not in foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, gold[0])
        else:
            if y <= 24:
                c = gold[3] if x < 15 else (gold[2] if x < 18 else gold[1])
            else:
                if x <= 12:
                    c = gold[4]
                elif x <= 16:
                    c = gold[3]
                elif x <= 19:
                    c = gold[2]
                else:
                    c = gold[1]
            px(img, x, y, c)
    px(img, 11, 26, gold[5])
    px(img, 12, 26, gold[5])
    hline(img, 11, 20, 25, gold[1])
    px(img, 12, 25, gold[2])
    px(img, 13, 25, gold[2])

    # 3. Cobalt ceramic planter belly (y=11..23)
    bowl_mask = set()
    for y in range(11, 24):
        t = max(0.0, (y - 11.0) / 12.6)
        hw = 9.6 * math.sqrt(max(0.0, 1.0 - 0.70 * t * t))
        for x in range(5, 27):
            if abs(x - 15.5) <= hw:
                bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        is_edge = any(
            (x + dx, y + dy) not in bowl_mask and (y + dy >= 11)
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge:
            px(img, x, y, blue[0])
        else:
            nx = (x - 15.5) / 9.5
            ny = (y - 11.0) / 12.5
            d_hi = math.hypot(nx + 0.45, ny - 0.35)
            if d_hi < 0.22:
                c = blue[5]
            elif d_hi < 0.55:
                c = blue[4]
            elif nx < 0.15 and ny < 0.80:
                c = blue[3]
            elif nx < 0.52 and ny < 0.90:
                c = blue[2]
            else:
                c = blue[1]
            px(img, x, y, c)

    # 4. Cobalt ceramic 3/4 top-down elliptical rim & dark soil bed (y=6..15)
    for y in range(6, 16):
        for x in range(5, 27):
            d_out = ((x - 15.5) / 9.7) ** 2 + ((y - 10.5) / 4.4) ** 2
            d_in = ((x - 15.5) / 7.3) ** 2 + ((y - 10.7) / 2.8) ** 2
            if d_out <= 1.0:
                if d_in <= 1.0:
                    # Dark soil bed inside top opening
                    if d_in > 0.76 and (y <= 10 or x <= 11):
                        sc = soil[0]
                    else:
                        pat = (x * 7 + y * 13) % 11
                        if pat in (0, 1):
                            sc = soil[0]
                        elif pat in (2, 3, 4):
                            sc = soil[2]
                        elif pat == 5 and x >= 13 and y >= 9:
                            sc = soil[3]
                        else:
                            sc = soil[1]
                    px(img, x, y, sc)
                else:
                    # Glazed cobalt rim
                    out_neighbors = sum(
                        1
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if ((x + dx - 15.5) / 9.7) ** 2 + ((y + dy - 10.5) / 4.4) ** 2 > 1.0
                    )
                    in_neighbors = sum(
                        1
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if ((x + dx - 15.5) / 7.3) ** 2 + ((y + dy - 10.7) / 2.8) ** 2 <= 1.0
                    )
                    if out_neighbors > 0:
                        px(img, x, y, blue[0])
                    elif in_neighbors > 0 and y <= 10:
                        px(img, x, y, blue[0])
                    else:
                        if y <= 8 and 9 <= x <= 14:
                            rc = blue[5]
                        elif x <= 15 and y <= 12:
                            rc = blue[4]
                        elif x <= 18:
                            rc = blue[3]
                        else:
                            rc = blue[2]
                        px(img, x, y, rc)

    # 5. Two broad green tulip shoots rising between the three raised gold tips
    left_shoot = [
        [None, 0, None, None, None, None],
        [0, 5, 0, None, None, None],
        [0, 6, 4, 0, None, None],
        [0, 6, 5, 3, 0, None],
        [0, 5, 5, 4, 2, 0],
        [0, 5, 4, 3, 2, 0],
        [None, 0, 4, 3, 2, 0],
        [None, 0, 4, 3, 1, 0],
        [None, None, 0, 3, 2, 0],
    ]
    stamp_rows(img, 9, 2, leaf, left_shoot)
    px(img, 11, 11, soil[0])
    px(img, 12, 11, leaf[1])
    px(img, 13, 11, soil[0])

    right_shoot = [
        [None, None, None, None, 0, None],
        [None, None, None, 0, 5, 0],
        [None, None, 0, 5, 4, 0],
        [None, 0, 6, 4, 3, 0],
        [0, 5, 4, 3, 2, 0],
        [0, 4, 4, 3, 1, 0],
        [0, 4, 3, 2, 0, None],
        [0, 3, 2, 0, None, None],
    ]
    stamp_rows(img, 17, 3, leaf, right_shoot)
    px(img, 18, 11, soil[0])
    px(img, 19, 11, leaf[1])
    px(img, 20, 11, soil[0])

    # 6. Gilded three-petal coronet stand cupping the cobalt bowl
    # Left raised petal (y=7..23)
    left_petal = [
        (4, 7, [0]),
        (3, 8, [0, 5, 0]),
        (3, 9, [0, 5, 4, 0]),
        (3, 10, [0, 5, 4, 3, 0]),
        (3, 11, [0, 5, 4, 2, 0]),
        (3, 12, [0, 4, 5, 3, 2, 0]),
        (4, 13, [0, 4, 4, 3, 0]),
        (4, 14, [0, 4, 4, 3, 0]),
        (4, 15, [0, 4, 4, 3, 2, 0]),
        (5, 16, [0, 4, 3, 2, 0]),
        (5, 17, [0, 4, 3, 2, 0]),
        (6, 18, [0, 4, 3, 2, 0]),
        (6, 19, [0, 3, 3, 2, 0]),
        (7, 20, [0, 3, 3, 2, 0]),
        (7, 21, [0, 3, 2, 1, 0]),
        (8, 22, [0, 3, 2, 1, 0]),
        (9, 23, [0, 3, 3, 2]),
    ]
    for x0, y0, cols in left_petal:
        for i, c_idx in enumerate(cols):
            px(img, x0 + i, y0, gold[c_idx])

    # Right raised petal (y=7..23)
    right_petal = [
        (27, 7, [0]),
        (26, 8, [0, 4, 0]),
        (25, 9, [0, 4, 2, 0]),
        (24, 10, [0, 4, 3, 1, 0]),
        (24, 11, [0, 3, 3, 1, 0]),
        (23, 12, [0, 3, 4, 2, 1, 0]),
        (23, 13, [0, 3, 3, 1, 0]),
        (23, 14, [0, 3, 2, 1, 0]),
        (22, 15, [0, 3, 3, 2, 1, 0]),
        (22, 16, [0, 3, 2, 1, 0]),
        (22, 17, [0, 3, 2, 1, 0]),
        (21, 18, [0, 3, 2, 1, 0]),
        (21, 19, [0, 2, 2, 1, 0]),
        (20, 20, [0, 2, 2, 1, 0]),
        (20, 21, [0, 2, 1, 1, 0]),
        (19, 22, [0, 2, 2, 1, 0]),
        (19, 23, [2, 2, 1, 0]),
    ]
    for x0, y0, cols in right_petal:
        for i, c_idx in enumerate(cols):
            px(img, x0 + i, y0, gold[c_idx])

    # Front-center raised petal peaking between the two shoots (y=10..23)
    center_petal = [
        (15, 10, [0, 0]),
        (14, 11, [0, 5, 4, 0]),
        (14, 12, [0, 5, 3, 0]),
        (13, 13, [0, 4, 5, 3, 2, 0]),
        (13, 14, [0, 4, 5, 3, 2, 0]),
        (13, 15, [0, 4, 4, 3, 2, 0]),
        (13, 16, [0, 4, 4, 3, 2, 0]),
        (13, 17, [0, 4, 4, 3, 1, 0]),
        (13, 18, [0, 4, 3, 3, 1, 0]),
        (13, 19, [0, 3, 4, 2, 1, 0]),
        (13, 20, [0, 3, 3, 2, 1, 0]),
        (13, 21, [0, 3, 3, 2, 1, 0]),
        (13, 22, [0, 3, 3, 2, 1, 0]),
        (12, 23, [3, 3, 3, 2, 2, 1, 1]),
    ]
    for x0, y0, cols in center_petal:
        for i, c_idx in enumerate(cols):
            px(img, x0 + i, y0, gold[c_idx])

    return img


def draw_court_fan_case():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    blue = R["blue"]
    gold = R["yellow"]
    steel = R["steel"]

    ax, ay = 18.0, 8.6
    rx, ry = 15.6, 6.9
    ang_min, ang_max = 152.0, 266.0

    top_plane = {}
    for y in range(1, 14):
        for x in range(1, 20):
            dx = (x - ax) / rx
            dy = (y - ay) / ry
            r = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx))
            if ang < 0:
                ang += 360.0
            if (ang_min <= ang <= ang_max) or (r <= 0.11 and x <= 18 and 8 <= y <= 10):
                u = min(1.0, max(0.0, (ang - ang_min) / (ang_max - ang_min)))
                r_max = 0.85 + 0.15 * abs(math.sin(5.0 * math.pi * u))
                if r <= r_max:
                    top_plane[(x, y)] = (r, r_max, u, ang)

    # 1. Contact shadow under shut fan case
    for (x, y) in top_plane:
        for sy, sc in ((y + 3, R["pavement"][0]), (y + 2, R["ink"][0])):
            if sy <= 15 and img.getpixel((x, sy))[3] == 0:
                px(img, x, sy, sc)
            if x + 1 <= 20 and sy <= 15 and img.getpixel((x + 1, sy))[3] == 0:
                px(img, x + 1, sy, R["pavement"][0])

    # 2. Broad ribbon handle contact shadow & loop (x=19..30, y=5..14)
    rcx, rcy = 24.4, 9.2
    rx_out, ry_out = 5.7, 3.8
    rx_in, ry_in = 2.9, 1.45
    ribbon_mask = set()
    for y in range(5, 14):
        for x in range(18, 31):
            d_out = ((x - rcx) / rx_out) ** 2 + ((y - rcy) / ry_out) ** 2
            d_in = ((x - rcx) / rx_in) ** 2 + ((y - rcy) / ry_in) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                ribbon_mask.add((x, y))

    # Ribbon floor shadow (preserving hollow loop interior!)
    for (x, y) in ribbon_mask:
        if y >= 10 and (x, y + 1) not in ribbon_mask:
            d_hole = ((x - rcx) / rx_in) ** 2 + ((y + 1 - rcy) / ry_in) ** 2
            if d_hole > 1.0 and y + 1 <= 15:
                px(img, x, y + 1, R["ink"][0] if y >= 12 else R["pavement"][0])

    # Shade broad blue silk ribbon loop
    for (x, y) in ribbon_mask:
        out_edge = any(
            ((x + dx - rcx) / rx_out) ** 2 + ((y + dy - rcy) / ry_out) ** 2 > 1.0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        in_edge = any(
            ((x + dx - rcx) / rx_in) ** 2 + ((y + dy - rcy) / ry_in) ** 2 <= 1.0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if out_edge:
            if y <= 6 and x <= 26:
                px(img, x, y, blue[1])
            else:
                px(img, x, y, blue[0])
        elif in_edge and (y >= 10 or x >= 27):
            px(img, x, y, blue[0])
        else:
            if y <= 7:
                c = blue[5] if 22 <= x <= 25 else blue[4]
            elif x >= 27:
                c = blue[4] if y <= 8 else (blue[3] if y == 9 else blue[2])
            elif y >= 11:
                c = blue[3] if x <= 24 else blue[2]
            else:
                c = blue[3]
            px(img, x, y, c)

    # Gold brocade keeper ring where ribbon meets hinge
    px(img, 20, 8, gold[4])
    px(img, 20, 9, gold[3])
    px(img, 20, 10, gold[2])
    px(img, 20, 11, gold[1])

    # 3. Extruded 3/4 front & right side-walls of the shut fan case (2px thickness)
    for (x, y), (r, r_max, u, ang) in top_plane.items():
        is_right_wall = x >= 16 and y <= 9
        c_mid = blue[1] if is_right_wall or x >= 14 else blue[2]
        if (x, y + 1) not in top_plane:
            px(img, x, y + 1, c_mid)
        if (x, y + 2) not in top_plane:
            px(img, x, y + 2, blue[0])

    # Shut case gold clasp pips along the front seam
    px(img, 8, 12, gold[3])
    px(img, 13, 11, gold[3])

    # 4. Top plane: scalloped gold edge + pleated blue silk surface
    top_set = set(top_plane.keys())
    for (x, y), (r, r_max, u, ang) in top_plane.items():
        is_top_border = any((x + dx, y + dy) not in top_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if r >= r_max - 0.22:
            # Scalloped gold edge
            if is_top_border and (y <= 8 or x <= 4 or u >= 0.85):
                px(img, x, y, gold[0])
            elif r >= r_max - 0.08:
                px(img, x, y, gold[0])
            else:
                lobe = abs(math.sin(5.0 * math.pi * u))
                if u < 0.68:
                    c = gold[5] if lobe > 0.82 else gold[4]
                else:
                    c = gold[3] if lobe > 0.5 else gold[2]
                px(img, x, y, c)
        else:
            # Blue silk case top plane with radiating fan-rib sheen
            if is_top_border:
                if ang < 162.0:
                    px(img, x, y, blue[3])
                else:
                    px(img, x, y, blue[0])
            elif r >= r_max - 0.27:
                px(img, x, y, gold[1] if u >= 0.6 else gold[2])
            else:
                fold = (5.0 * u) % 1.0
                if fold < 0.42:
                    c = blue[5] if (u < 0.62 and 0.28 < r < 0.62) else blue[4]
                elif fold < 0.80:
                    c = blue[3] if u < 0.78 else blue[2]
                else:
                    c = blue[2] if u < 0.78 else blue[1]
                px(img, x, y, c)

    # 5. Narrow metallic hinge capping the converging tip (x=17..19, y=8..11)
    hinge_rows = [
        [0, 0, None],
        [5, 4, 2],
        [3, None, 1],
        [0, 0, 0],
    ]
    stamp_rows(img, 17, 8, gold, hinge_rows)
    px(img, 18, 10, steel[5])
    px(img, 19, 8, gold[0])

    return img


def draw_royal_litter_trunk():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    red = R["red"]
    gold = R["yellow"]
    wood = R["wood"]
    cedar = R["cedar"]

    # 1. Soft opaque contact shadows under trunk & four feet
    fill_ellipse(img, 23.5, 28.0, 11.2, 2.1, R["pavement"][0])
    fill_ellipse(img, 23.5, 27.6, 8.8, 1.4, R["ink"][0])

    for x1, x2, y_pad in ((8, 12, 24), (35, 39, 24), (11, 16, 29), (31, 36, 29)):
        rect(img, x1, y_pad, x2, y_pad + 1, R["pavement"][0])
        hline(img, x1 + 1, x2 - 1, y_pad, R["ink"][0])

    # 2. Rear gold feet (clearly visible at back-left x=8..11 & back-right x=36..39, y=20..24)
    rear_left_foot = [
        [None, None, 0, 0],
        [None, 0, 4, 3],
        [None, 0, 4, 2],
        [0, 4, 3, 1],
        [0, 0, 0, 0],
    ]
    stamp_rows(img, 8, 20, gold, rear_left_foot)

    rear_right_foot = [
        [0, 0, None, None],
        [2, 3, 0, None],
        [1, 2, 0, None],
        [1, 2, 3, 0],
        [0, 0, 0, 0],
    ]
    stamp_rows(img, 36, 20, gold, rear_right_foot)

    # 3. Rear short carrying poles projecting beneath back of domed lid (y=8..11)
    # Left rear pole (x=3..11)
    hline(img, 3, 11, 8, wood[0])
    hline(img, 3, 11, 11, wood[0])
    hline(img, 3, 4, 8, gold[0])
    hline(img, 3, 4, 11, gold[0])
    px(img, 3, 9, gold[0])
    px(img, 4, 9, gold[4])
    hline(img, 5, 10, 9, cedar[4])
    px(img, 11, 9, gold[3])
    px(img, 3, 10, gold[0])
    px(img, 4, 10, gold[2])
    hline(img, 5, 10, 10, wood[3])
    px(img, 11, 10, gold[2])

    # Right rear pole (x=36..44)
    hline(img, 36, 44, 8, wood[0])
    hline(img, 36, 44, 11, wood[0])
    hline(img, 43, 44, 8, gold[0])
    hline(img, 43, 44, 11, gold[0])
    px(img, 36, 9, gold[2])
    hline(img, 37, 42, 9, cedar[3])
    px(img, 43, 9, gold[3])
    px(img, 44, 9, gold[0])
    px(img, 36, 10, gold[1])
    hline(img, 37, 42, 10, wood[2])
    px(img, 43, 10, gold[1])
    px(img, 44, 10, gold[0])

    # 4. Receding left & right side walls of the square vermilion trunk (x=11..12 & x=35..36)
    vline(img, 11, 9, 22, red[0])
    px(img, 12, 24, red[0])
    vline(img, 12, 10, 17, red[3])
    vline(img, 12, 18, 23, red[2])

    vline(img, 36, 9, 22, red[0])
    px(img, 35, 24, red[0])
    vline(img, 35, 10, 23, red[1])

    # 5. Square vermilion front wardrobe face (x=13..34, y=12..25)
    rect(img, 13, 12, 34, 24, red[2])
    hline(img, 13, 34, 25, red[0])
    vline(img, 13, 13, 24, red[4])
    vline(img, 34, 13, 24, red[1])
    hline(img, 13, 23, 12, red[1])
    hline(img, 24, 34, 12, red[0])

    # Double wardrobe door seam
    vline(img, 23, 13, 24, red[0])
    vline(img, 24, 13, 23, red[3])

    # Left wardrobe door recessed lacquer panel (x=15..21, y=14..22)
    rect(img, 16, 15, 20, 21, red[3])
    rect(img, 16, 15, 18, 18, red[4])
    px(img, 16, 15, red[5])
    px(img, 17, 15, red[5])
    hline(img, 15, 21, 14, red[1])
    vline(img, 15, 14, 22, red[1])
    hline(img, 16, 21, 22, red[3])
    vline(img, 21, 15, 22, red[3])

    # Right wardrobe door recessed lacquer panel (x=26..32, y=14..22)
    rect(img, 27, 15, 31, 21, red[2])
    rect(img, 27, 15, 29, 17, red[3])
    rect(img, 30, 20, 31, 21, red[1])
    hline(img, 26, 32, 14, red[1])
    vline(img, 26, 14, 22, red[1])
    hline(img, 27, 32, 22, red[2])

    # Gold corner brackets, hinges & central royal lockplate on front face
    rect(img, 13, 12, 14, 13, gold[4])
    px(img, 15, 12, gold[3])
    rect(img, 33, 12, 34, 13, gold[2])
    px(img, 32, 12, gold[2])
    px(img, 14, 16, gold[4])
    px(img, 14, 21, gold[3])
    px(img, 33, 16, gold[3])
    px(img, 33, 21, gold[2])

    lockplate = [
        [None, 0, 4, 4, 0, None],
        [0, 5, 4, 3, 2, 0],
        [0, 4, 1, 1, 3, 0],
        [0, 3, 3, 1, 2, 0],
        [None, 0, 2, 2, 0, None],
    ]
    stamp_rows(img, 21, 16, gold, lockplate)

    # 6. Front short carrying poles projecting beneath domed lid (y=13..16)
    # Gold side pole-brackets
    hline(img, 11, 12, 12, gold[0])
    vline(img, 11, 13, 15, gold[4])
    vline(img, 12, 13, 15, gold[3])
    hline(img, 11, 12, 16, gold[0])

    hline(img, 35, 36, 12, gold[0])
    vline(img, 35, 13, 15, gold[3])
    vline(img, 36, 13, 15, gold[2])
    hline(img, 35, 36, 16, gold[0])

    # Left front pole (x=1..10, y=13..16)
    hline(img, 1, 10, 13, wood[0])
    hline(img, 1, 10, 16, wood[0])
    hline(img, 1, 3, 13, gold[0])
    hline(img, 1, 3, 16, gold[0])
    px(img, 1, 14, gold[0])
    px(img, 2, 14, gold[5])
    px(img, 3, 14, gold[4])
    hline(img, 4, 10, 14, cedar[5])
    px(img, 1, 15, gold[0])
    px(img, 2, 15, gold[3])
    px(img, 3, 15, gold[2])
    hline(img, 4, 10, 15, wood[4])

    # Right front pole (x=37..46, y=13..16)
    hline(img, 37, 46, 13, wood[0])
    hline(img, 37, 46, 16, wood[0])
    hline(img, 44, 46, 13, gold[0])
    hline(img, 44, 46, 16, gold[0])
    hline(img, 37, 43, 14, cedar[4])
    px(img, 44, 14, gold[4])
    px(img, 45, 14, gold[3])
    px(img, 46, 14, gold[0])
    hline(img, 37, 43, 15, wood[3])
    px(img, 44, 15, gold[2])
    px(img, 45, 15, gold[1])
    px(img, 46, 15, gold[0])

    # 7. Domed lid (3/4 top-down top plane, x=10..37, y=2..11)
    lid_spans = {
        2: (17, 30),
        3: (14, 33),
        4: (12, 35),
        5: (11, 36),
        6: (10, 37),
        7: (10, 37),
        8: (10, 37),
        9: (11, 36),
        10: (11, 36),
        11: (12, 35),
    }
    lid_mask = set()
    for y, (x1, x2) in lid_spans.items():
        for x in range(x1, x2 + 1):
            lid_mask.add((x, y))

    for (x, y) in lid_mask:
        is_edge = any((x + dx, y + dy) not in lid_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if y == 11:
            px(img, x, y, gold[0])
        elif y == 10:
            if x in (11, 36):
                px(img, x, y, gold[0])
            elif x <= 18:
                px(img, x, y, gold[5] if 14 <= x <= 17 else gold[4])
            elif x <= 29:
                px(img, x, y, gold[3])
            else:
                px(img, x, y, gold[2])
        elif is_edge:
            px(img, x, y, red[0])
        else:
            d = math.hypot((x - 18.5) / 7.2, (y - 4.8) / 2.8)
            if d < 0.42:
                c = red[5]
            elif d < 0.90:
                c = red[4]
            elif d < 1.50:
                c = red[3]
            elif d < 2.05:
                c = red[2]
            else:
                c = red[1]
            px(img, x, y, c)

    # Receding gold lid side-rims & arching gilded dome straps
    px(img, 10, 8, gold[0])
    px(img, 11, 8, gold[4])
    px(img, 11, 9, gold[0])
    px(img, 12, 9, gold[4])
    px(img, 37, 8, gold[0])
    px(img, 36, 8, gold[2])
    px(img, 36, 9, gold[0])
    px(img, 35, 9, gold[2])

    for y in range(3, 10):
        lx = 18 if y <= 4 else 17
        rx_s = 29 if y <= 4 else 30
        px(img, lx, y, gold[5] if 4 <= y <= 5 else gold[4])
        px(img, lx + 1, y, gold[3] if y <= 6 else gold[2])
        px(img, rx_s, y, gold[3] if 4 <= y <= 6 else gold[2])
        px(img, rx_s + 1, y, gold[2] if y <= 5 else gold[1])

    # Central lid gold clasp overhang
    px(img, 23, 10, gold[5])
    px(img, 24, 10, gold[4])
    px(img, 23, 11, gold[3])
    px(img, 24, 11, gold[2])

    # 8. Front gold feet (front-left x=12..16 & front-right x=31..35, y=25..29)
    front_left_foot = [
        [None, 0, 5, 4, 0],
        [0, 5, 4, 3, 0],
        [0, 4, 3, 0, None],
        [0, 5, 4, 3, 0],
        [0, 0, 0, 0, 0],
    ]
    stamp_rows(img, 12, 25, gold, front_left_foot)

    front_right_foot = [
        [0, 3, 2, 0, None],
        [0, 3, 3, 2, 0],
        [None, 0, 3, 2, 0],
        [0, 4, 3, 2, 0],
        [0, 0, 0, 0, 0],
    ]
    stamp_rows(img, 31, 25, gold, front_right_foot)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Ensure ImageDraw is available per contract
    _ = ImageDraw

    sprites = [
        ("fa-coronet-tulip-planter", (32, 32), draw_coronet_tulip_planter()),
        ("fa-court-fan-case", (32, 16), draw_court_fan_case()),
        ("fa-royal-litter-trunk", (48, 32), draw_royal_litter_trunk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()