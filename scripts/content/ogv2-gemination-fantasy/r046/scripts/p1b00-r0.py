import math
import os
import random
import sys
from pathlib import Path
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
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def is_border_4(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def dist_point_to_segment(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return math.hypot(px - x1, py - y1), 0.0, 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    d = math.hypot(px - proj_x, py - proj_y)
    # Signed perpendicular offset (positive = right of ray direction from start to tip)
    length = math.sqrt(l2)
    nx, ny = -vy / length, vx / length
    side = (px - proj_x) * nx + (py - proj_y) * ny
    return d, t, side


def draw_crown_backed_settee():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gilt = PAL["yellow"]
    velvet = PAL["blue"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Opaque soft contact shadow under scroll feet and recessed seat frame
    hline(img, 5, 12, 30, pave[0])
    hline(img, 35, 42, 30, pave[0])
    hline(img, 4, 13, 29, pave[0])
    hline(img, 34, 43, 29, pave[0])
    hline(img, 5, 11, 29, ink[0])
    hline(img, 36, 42, 29, ink[0])
    hline(img, 12, 35, 28, pave[0])
    hline(img, 11, 36, 27, pave[0])
    hline(img, 12, 35, 26, ink[0])

    # 2. Continuous gilt backboard cut into five symmetric crown points
    half_profile = {
        4: 8, 5: 6, 6: 5, 7: 4, 8: 3, 9: 3, 10: 5, 11: 7,
        12: 8,
        13: 6, 14: 4, 15: 2, 16: 2, 17: 4, 18: 6,
        19: 7, 20: 7,
        21: 5, 22: 3, 23: 1,
    }
    top_y = {}
    for x in range(4, 24):
        top_y[x] = half_profile[x]
        top_y[47 - x] = half_profile[x]

    back_mask = [[False] * w for _ in range(h)]
    for x in range(4, 44):
        for y in range(top_y[x], 16):
            back_mask[y][x] = True

    peak_centers = [8.5, 15.5, 23.5, 31.5, 38.5]
    for y in range(h):
        for x in range(w):
            if not back_mask[y][x]:
                continue
            ty = top_y[x]
            dy = y - ty
            if is_border_4(back_mask, x, y, w, h) and y < 14:
                put(img, x, y, gilt[0])
            else:
                # Slope direction for top-left lighting
                left_ty = top_y.get(x - 1, ty + 2)
                right_ty = top_y.get(x + 1, ty + 2)
                slope = right_ty - left_ty  # >0 means facing left (lit), <0 facing right
                if dy <= 2:
                    # 3/4 top bevel thickness of crown backboard
                    if x < 28 and slope >= 0:
                        col = gilt[5] if dy == 1 else gilt[4]
                    elif slope >= 0:
                        col = gilt[4]
                    else:
                        col = gilt[3] if x < 32 else gilt[2]
                elif dy == 3:
                    # Front crest ridge separating top bevel from carved face
                    col = gilt[4] if x < 26 else gilt[3]
                else:
                    # Carved gilt front face with 5 embossed crown ribs
                    min_dist = min(abs(x - pc) for pc in peak_centers)
                    if min_dist < 0.8:
                        col = gilt[4] if x < 28 else gilt[3]
                    elif min_dist < 1.8:
                        # Left side of rib brighter than right side
                        nearest = min(peak_centers, key=lambda pc: abs(x - pc))
                        if x < nearest:
                            col = gilt[4] if x < 30 else gilt[3]
                        else:
                            col = gilt[2] if x < 32 else gilt[1]
                    else:
                        # Recessed gilt panel between ribs
                        if y >= 11:
                            col = gilt[1]
                        else:
                            col = gilt[3] if x < 18 else (gilt[2] if x < 34 else gilt[1])
                put(img, x, y, col)

    # Specular crown finial pearls/gold tips on the 5 points
    for px1, px2 in ((8, 9), (15, 16), (23, 24), (31, 32), (38, 39)):
        py = top_y[px1]
        put(img, px1, py + 1, gilt[5])
        put(img, px2, py + 1, gilt[4] if px2 > 26 else gilt[5])
        # Subtle carved jewel motif under each peak
        put(img, px1, py + 4, gilt[5] if px1 < 30 else gilt[4])
        put(img, px2, py + 4, gilt[2])

    # 3. Twin blue velvet seat pads (clear 3/4 top plane y=12..19 + front roll y=20..22)
    for pad_idx, (x0, x1) in enumerate(((7, 23), (24, 40))):
        for y in range(12, 23):
            for x in range(x0, x1 + 1):
                # Rounded cushion corners
                if y == 12 and (x == x0 or x == x1):
                    put(img, x, y, velvet[0])
                    continue
                if x == x0 or x == x1 or y == 12 or y == 22:
                    # Outlines and deep center seam between twin pads
                    if y == 12 and x0 + 1 <= x <= x1 - 1:
                        put(img, x, y, velvet[0] if x in (x0 + 1, x1 - 1) else velvet[1])
                    elif x == 23 and 14 <= y <= 19:
                        put(img, x, y, velvet[1])
                    elif x == 24 and 13 <= y <= 22:
                        put(img, x, y, velvet[0])
                    else:
                        put(img, x, y, velvet[0])
                    continue

                rel_x = (x - x0) / float(x1 - x0)
                if y <= 18:
                    # Lush 3/4 velvet top plane
                    if pad_idx == 0:
                        if 0.12 <= rel_x <= 0.55 and 13 <= y <= 15:
                            col = velvet[5]
                        elif rel_x <= 0.75 and y <= 17:
                            col = velvet[4]
                        elif rel_x <= 0.88:
                            col = velvet[3]
                        else:
                            col = velvet[2]
                    else:
                        if 0.12 <= rel_x <= 0.42 and 13 <= y <= 15:
                            col = velvet[5]
                        elif rel_x <= 0.65 and y <= 17:
                            col = velvet[4]
                        elif rel_x <= 0.84:
                            col = velvet[3]
                        else:
                            col = velvet[2]
                elif y == 19:
                    # Piped front welt edge of cushion top
                    col = velvet[4] if (rel_x < 0.65 and pad_idx == 0) or (rel_x < 0.5 and pad_idx == 1) else velvet[3]
                elif y == 20:
                    # Front cushion face upper
                    col = velvet[3] if rel_x < 0.35 and pad_idx == 0 else (velvet[2] if rel_x < 0.8 else velvet[1])
                else:
                    # Front cushion face lower (y == 21)
                    col = velvet[2] if rel_x < 0.45 and pad_idx == 0 else velvet[1]
                put(img, x, y, col)

        # Velvet tufting dimples (2 per cushion)
        tufts = [(12, 16), (18, 16)] if pad_idx == 0 else [(29, 16), (35, 16)]
        for tx, ty in tufts:
            put(img, tx, ty, velvet[1])
            put(img, tx, ty - 1, velvet[5] if tx < 32 else velvet[4])
            put(img, tx - 1, ty, velvet[4])
            put(img, tx + 1, ty, velvet[2])

    # 4. Scrolled gilt side armrests with 3/4 top planes
    # Left armrest (x=2..7, y=10..22)
    for y in range(10, 23):
        x_start = 3 if y < 14 else 2
        x_end = 7
        for x in range(x_start, x_end + 1):
            if (y == 10 and x >= 4) or (y == 14 and x == 2) or y == 22 or x == x_start or x == x_end:
                if y == 10 and x == 3:
                    continue
                put(img, x, y, gilt[0])
            elif y <= 16:
                # 3/4 sloping top surface of armrest
                col = gilt[5] if x <= 4 else gilt[4]
                put(img, x, y, col)
            else:
                # Front scroll face of armrest
                col = gilt[4] if (x <= 4 and y <= 18) else (gilt[3] if y <= 20 else gilt[2])
                put(img, x, y, col)
    put(img, 5, 19, gilt[1])  # Scroll volute eye
    put(img, 4, 18, gilt[5])

    # Right armrest (x=40..45, y=10..22)
    for y in range(10, 23):
        x_start = 40
        x_end = 44 if y < 14 else 45
        for x in range(x_start, x_end + 1):
            if (y == 10 and x <= 43) or (y == 14 and x == 45) or y == 22 or x == x_start or x == x_end:
                if y == 10 and x == 44:
                    continue
                put(img, x, y, gilt[0])
            elif y <= 16:
                col = gilt[4] if x <= 42 else gilt[3]
                put(img, x, y, col)
            else:
                col = gilt[3] if (x <= 42 and y <= 18) else (gilt[2] if y <= 20 else gilt[1])
                put(img, x, y, col)
    put(img, 42, 19, gilt[1])
    put(img, 42, 18, gilt[4])

    # 5. Carved gilt front seat rail / apron (y=23..25)
    hline(img, 4, 43, 23, gilt[3])
    hline(img, 5, 22, 23, gilt[4])
    hline(img, 38, 42, 23, gilt[2])
    put(img, 4, 23, gilt[0])
    put(img, 43, 23, gilt[0])

    hline(img, 5, 42, 24, gilt[2])
    hline(img, 5, 19, 24, gilt[3])
    hline(img, 37, 42, 24, gilt[1])
    put(img, 4, 24, gilt[0])
    put(img, 43, 24, gilt[0])

    hline(img, 11, 36, 25, gilt[0])
    # Central carved gilt rosette on front rail
    hline(img, 21, 26, 24, gilt[4])
    put(img, 23, 23, gilt[5])
    put(img, 24, 23, gilt[4])
    put(img, 23, 24, gilt[5])
    put(img, 25, 24, gilt[2])
    hline(img, 22, 25, 25, gilt[3])
    put(img, 21, 25, gilt[0])
    put(img, 26, 25, gilt[0])
    hline(img, 22, 25, 26, gilt[0])

    # 6. Two stout scroll feet at the front (x=4..11 and x=36..43, y=24..29)
    # Left stout scroll foot
    left_foot_pixels = {
        24: [(4, 0), (5, 5), (6, 5), (7, 4), (8, 3), (9, 2), (10, 0)],
        25: [(3, 0), (4, 4), (5, 5), (6, 4), (7, 3), (8, 2), (9, 0)],
        26: [(3, 0), (4, 4), (5, 5), (6, 4), (7, 3), (8, 2), (9, 3), (10, 0)],
        27: [(3, 0), (4, 3), (5, 4), (6, 3), (7, 2), (8, 1), (9, 4), (10, 3), (11, 0)],
        28: [(4, 0), (5, 2), (6, 3), (7, 3), (8, 2), (9, 2), (10, 1), (11, 0)],
        29: [(5, 0), (6, 0), (7, 0), (8, 0), (9, 0), (10, 0)],
    }
    for y, row in left_foot_pixels.items():
        for x, shade in row:
            put(img, x, y, gilt[shade])

    # Right stout scroll foot (mirrored geometry, shaded darker on right)
    right_shade_map = {0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 4}
    for y, row in left_foot_pixels.items():
        for lx, shade in row:
            rx = 47 - lx
            r_shade = right_shade_map[shade]
            # Keep inner scroll tip visible on top-left face of right volute
            if y == 27 and lx == 9:
                r_shade = 4
            elif y == 27 and lx == 8:
                r_shade = 1
            put(img, rx, y, gilt[r_shade])

    return img


def draw_royal_hat_trunk():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    crimson = PAL["maple"]
    brass = PAL["yellow"]
    hat_blue = PAL["blue"]
    cream = PAL["cream"]
    white = PAL["white"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow
    for y in range(25, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 27.6) / 2.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.58 else pave[0])

    # 2. Open oval trunk lid standing up behind the open top (y=1..10, x=6..25)
    lid_mask = [[False] * w for _ in range(h)]
    for y in range(1, 11):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 5.8) / 4.8
            if dx * dx + dy * dy <= 1.0:
                lid_mask[y][x] = True

    for y in range(1, 11):
        for x in range(6, 26):
            if not lid_mask[y][x]:
                continue
            dx = (x - 15.5) / 9.2
            dy = (y - 5.8) / 4.8
            r2 = dx * dx + dy * dy
            if is_border_4(lid_mask, x, y, w, h):
                put(img, x, y, crimson[0])
            elif r2 >= 0.62:
                # Crimson outer rim + brass inner trim of open lid
                if r2 < 0.72 and y <= 6:
                    put(img, x, y, brass[4] if x < 16 else brass[2])
                else:
                    put(img, x, y, crimson[4] if x < 13 else (crimson[3] if x < 19 else crimson[2]))
            else:
                # Cream silk interior lining of the open lid
                if y >= 7:
                    col = cream[1]
                elif x < 13:
                    col = cream[5]
                elif x < 18:
                    col = cream[4]
                else:
                    col = cream[3]
                put(img, x, y, col)

    # Top brass clasp loop on open lid rim (matches front buckle)
    put(img, 15, 1, brass[0])
    put(img, 16, 1, brass[0])
    put(img, 15, 2, brass[5])
    put(img, 16, 2, brass[3])

    # 3. Tall oval crimson hat trunk body (x=5..26, y=9..29)
    cx = 15.5
    rx = 10.5
    body_mask = [[False] * w for _ in range(h)]
    rim_front_y = {}
    bot_y = {}
    for x in range(5, 27):
        dx = (x - cx) / rx
        c = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top_back = int(round(12.6 - 3.8 * c))
        y_rf = int(round(12.8 + 4.2 * c))
        y_bt = int(round(25.0 + 4.0 * c))
        rim_front_y[x] = y_rf
        bot_y[x] = y_bt
        for y in range(y_top_back, y_bt + 1):
            body_mask[y][x] = True

    for y in range(8, 30):
        for x in range(5, 27):
            if not body_mask[y][x]:
                continue
            y_rf = rim_front_y[x]
            y_bt = bot_y[x]
            if x == 5 or x == 26 or y == y_bt:
                put(img, x, y, crimson[0])
                continue
            if y < y_rf:
                # Open mouth interior before placing hat
                put(img, x, y, crimson[0] if y <= 10 else cream[0])
                continue

            # Cylindrical shading across oval crimson trunk face
            if x <= 7:
                base_c = 2
            elif x <= 10:
                base_c = 5 if x in (9, 10) else 4
            elif x <= 13:
                base_c = 4
            elif x <= 17:
                base_c = 3
            elif x <= 21:
                base_c = 2
            else:
                base_c = 1

            if y == y_rf:
                # Brass upper mouth rim
                b_idx = 5 if 8 <= x <= 11 else (4 if x <= 15 else (3 if x <= 20 else 2))
                put(img, x, y, brass[b_idx])
            elif y == y_rf + 1:
                # Shadow/molding directly under rim & overhanging hat brim
                put(img, x, y, crimson[1] if x < 18 else crimson[0])
            elif y == y_bt - 1:
                # Brass reinforced bottom trim band
                b_idx = 4 if 8 <= x <= 12 else (3 if x <= 17 else (2 if x <= 21 else 1))
                put(img, x, y, brass[b_idx])
            elif y == y_bt - 2:
                put(img, x, y, crimson[max(1, base_c - 1)])
            else:
                put(img, x, y, crimson[base_c])

    # Subtle vertical side brass rivets / leather seam accents on trunk cylinder
    for sy in range(17, 26, 3):
        put(img, 8, sy, brass[4])
        put(img, 23, sy, brass[2])

    # 4. Broad blue feathered hat filling the round open top (x=2..28, y=4..17)
    # 4a. Broad cavalier blue brim
    brim_mask = [[False] * w for _ in range(h)]
    for y in range(6, 18):
        for x in range(2, 29):
            # Slight jaunty upward sweep on the left side of brim
            lift = max(0.0, (11.0 - x) * 0.22) if x < 11 else -max(0.0, (x - 20.0) * 0.08)
            dx = (x - 15.3) / 12.8
            dy = ((y + lift) - 12.2) / 4.3
            if dx * dx + dy * dy <= 1.0:
                brim_mask[y][x] = True

    for y in range(6, 18):
        for x in range(2, 29):
            if not brim_mask[y][x]:
                continue
            if is_border_4(brim_mask, x, y, w, h):
                put(img, x, y, hat_blue[0])
                # Cast contact shadow onto crimson trunk front below brim
                if y >= 15 and 6 <= x <= 25 and body_mask[min(31, y + 1)][x]:
                    put(img, x, y + 1, crimson[0] if x > 18 else crimson[1])
            else:
                if x <= 8 and y <= 11:
                    col = hat_blue[5]
                elif x <= 15 and y <= 14:
                    col = hat_blue[4]
                elif x <= 21:
                    col = hat_blue[3]
                elif x <= 25:
                    col = hat_blue[2]
                else:
                    col = hat_blue[1]
                put(img, x, y, col)

    # 4b. Rounded royal blue hat crown (x=9..21, y=5..12) + gold hatband
    crown_mask = [[False] * w for _ in range(h)]
    for y in range(5, 13):
        for x in range(9, 22):
            dx = (x - 15.0) / 6.2
            if y <= 8:
                dy = (y - 8.0) / 2.8
                if dx * dx + dy * dy <= 1.0:
                    crown_mask[y][x] = True
            else:
                dy = (y - 10.2) / 2.4
                if abs(dx) <= 0.96 and (y <= 10 or dx * dx + ((y - 10.0) / 2.3) ** 2 <= 1.0):
                    crown_mask[y][x] = True

    for y in range(5, 13):
        for x in range(9, 22):
            if not crown_mask[y][x]:
                continue
            if x == 9 or x == 21 or (y <= 7 and is_border_4(crown_mask, x, y, w, h)):
                put(img, x, y, hat_blue[0])
            elif is_border_4(crown_mask, x, y, w, h) and y >= 11:
                # Gold hatband resting on brim
                b_col = brass[5] if x <= 13 else (brass[4] if x <= 16 else (brass[3] if x <= 19 else brass[2]))
                put(img, x, y, b_col)
            elif y == 11:
                b_col = brass[5] if x <= 13 else (brass[4] if x <= 16 else (brass[3] if x <= 19 else brass[2]))
                put(img, x, y, b_col)
            elif y <= 7:
                # 3/4 top plane of crown
                put(img, x, y, hat_blue[5] if x <= 14 else hat_blue[4])
            else:
                col = hat_blue[4] if x <= 13 else (hat_blue[3] if x <= 17 else hat_blue[2])
                put(img, x, y, col)

    # 4c. Sweeping royal plume feather arching across hat & drooping right
    feather_pts = [
        # Spine and lush barbs from left brooch (10,10) over top-right to (27,11)
        (11, 9, white[5]), (11, 8, white[6]),
        (12, 8, white[5]), (12, 7, white[6]), (12, 6, hat_blue[5]),
        (13, 7, white[5]), (13, 6, white[6]), (13, 5, white[6]),
        (14, 7, hat_blue[5]), (14, 6, white[6]), (14, 5, white[6]),
        (15, 7, white[4]), (15, 6, white[6]), (15, 5, white[5]),
        (16, 7, hat_blue[5]), (16, 6, white[6]), (16, 5, white[6]),
        (17, 7, white[4]), (17, 6, white[6]), (17, 5, white[5]),
        (18, 8, hat_blue[4]), (18, 7, white[5]), (18, 6, white[6]), (18, 5, hat_blue[5]),
        (19, 8, white[4]), (19, 7, white[6]), (19, 6, white[5]),
        (20, 9, hat_blue[4]), (20, 8, white[5]), (20, 7, white[6]), (20, 6, white[4]),
        (21, 9, white[4]), (21, 8, white[6]), (21, 7, white[5]),
        (22, 10, hat_blue[4]), (22, 9, white[5]), (22, 8, white[6]), (22, 7, hat_blue[5]),
        (23, 10, white[4]), (23, 9, white[6]), (23, 8, white[5]),
        (24, 11, hat_blue[4]), (24, 10, white[5]), (24, 9, white[6]), (24, 8, white[3]),
        (25, 11, white[4]), (25, 10, white[5]), (25, 9, white[4]),
        (26, 11, white[5]), (26, 10, white[3]),
    ]
    # Crisp dark outline under/around feather where it crosses over crown & right rim
    f_set = {(fx, fy) for fx, fy, _ in feather_pts}
    for fx, fy in f_set:
        for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)):
            if (nx, ny) not in f_set and ny >= 4:
                if ny <= 6 and not lid_mask[ny][nx]:
                    put(img, nx, ny, white[0])
                elif ny >= 8 and nx >= 18:
                    put(img, nx, ny, hat_blue[0])
    for fx, fy, fcol in feather_pts:
        put(img, fx, fy, fcol)

    # Gold feather brooch clasp on hatband
    put(img, 10, 10, brass[0])
    put(img, 10, 9, brass[5])
    put(img, 11, 10, brass[4])

    # 5. Prominent brass buckle centered on the near side (x=12..19, y=18..24)
    # Vertical leather clasp strap centered at x=14..17
    for sy in range(17, 27):
        put(img, 14, sy, crimson[0])
        put(img, 15, sy, crimson[2])
        put(img, 16, sy, crimson[1])
        put(img, 17, sy, crimson[0])

    # Rounded-rectangle brass buckle (symmetric: 12+19 = 31)
    hline(img, 13, 18, 19, brass[0])
    hline(img, 13, 18, 24, brass[0])
    vline(img, 12, 20, 23, brass[0])
    vline(img, 19, 20, 23, brass[0])

    # Gleaming brass buckle frame
    hline(img, 13, 15, 20, brass[5])
    hline(img, 16, 17, 20, brass[4])
    put(img, 18, 20, brass[3])

    put(img, 13, 21, brass[5])
    put(img, 13, 22, brass[4])
    put(img, 18, 21, brass[3])
    put(img, 18, 22, brass[2])

    hline(img, 13, 14, 23, brass[4])
    hline(img, 15, 17, 23, brass[3])
    put(img, 18, 23, brass[2])

    # Buckle inner recess and central brass pin/tongue
    put(img, 14, 21, crimson[0])
    put(img, 14, 22, crimson[0])
    put(img, 17, 21, crimson[0])
    put(img, 17, 22, crimson[0])
    put(img, 15, 21, brass[5])
    put(img, 16, 21, brass[4])
    put(img, 15, 22, brass[4])
    put(img, 16, 22, brass[2])

    return img


def draw_pearl_shell_washstand():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    marble = PAL["white"]
    pearl = PAL["cream"]
    pave = PAL["pavement"]
    conc = PAL["concrete"]

    # 1. Soft opaque ground contact shadow
    for y in range(42, 47):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 44.2) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, pave[0] if d2 < 0.55 else conc[0])

    # 2. Thick fluted foot & molded marble plinth base (y=30..45)
    # 2a. Molded oval base plinth (x=6..25, y=39..45)
    plinth_mask = [[False] * w for _ in range(h)]
    plinth_top_y = {}
    plinth_bot_y = {}
    for x in range(6, 26):
        dx = (x - 15.5) / 9.6
        c = math.sqrt(max(0.0, 1.0 - dx * dx))
        yt = int(round(40.2 - 1.0 * c)) if abs(dx) > 0.75 else int(round(40.0 + 1.4 * c))
        yb = int(round(42.6 + 2.4 * c))
        plinth_top_y[x] = yt
        plinth_bot_y[x] = yb
        for y in range(min(yt, 40), yb + 1):
            if y == 39 and abs(dx) < 0.72:
                continue
            plinth_mask[y][x] = True

    for y in range(39, 46):
        for x in range(6, 26):
            if not plinth_mask[y][x]:
                continue
            yb = plinth_bot_y[x]
            if x == 6 or x == 25 or y == yb or (y == 39 and is_border_4(plinth_mask, x, y, w, h)):
                put(img, x, y, marble[0])
            elif y <= plinth_top_y[x] + 1:
                # 3/4 top torus ring of base foot
                col = pearl[6] if x <= 11 else (marble[6] if x <= 15 else (marble[5] if x <= 19 else marble[3]))
                put(img, x, y, col)
            else:
                # Vertical molded step of plinth
                col = marble[5] if x <= 11 else (marble[4] if x <= 16 else (marble[3] if x <= 20 else marble[2]))
                if y == yb - 1 and x >= 18:
                    col = marble[1]
                put(img, x, y, col)

    # 2b. Thick fluted column shaft (x=8..23, y=30..41)
    for x in range(8, 24):
        dx = (x - 15.5) / 7.6
        c = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_col_bot = int(round(39.6 + 1.4 * c))
        for y in range(30, y_col_bot + 1):
            if x == 8 or x == 23:
                put(img, x, y, marble[0])
                continue
            if y == y_col_bot:
                put(img, x, y, marble[2] if x < 16 else marble[1])
                continue

            # 5 sculpted vertical flutes separated by bright arris ridges
            if x == 11:
                col = pearl[6] if 34 <= y <= 38 else marble[6]
            elif x == 14:
                col = marble[6]
            elif x == 17:
                col = marble[5]
            elif x == 20:
                col = marble[4]
            elif x in (9, 10):
                # Flute 1 (far left)
                col = marble[4] if x == 9 else marble[5]
            elif x in (12, 13):
                # Flute 2
                col = marble[3] if x == 12 else marble[5]
            elif x in (15, 16):
                # Flute 3 (center)
                col = marble[2] if x == 15 else marble[4]
            elif x in (18, 19):
                # Flute 4
                col = marble[2] if x == 18 else marble[3]
            else:
                # Flute 5 (x in 21, 22)
                col = marble[1] if x == 21 else marble[2]

            # Arched flute caps and under-basin overhang shadow at y=30..32
            if y <= 31:
                col = marble[1] if x < 17 else marble[0]
            elif y == 32:
                col = marble[3] if x in (11, 14) else (marble[2] if x < 18 else marble[1])
            put(img, x, y, col)

    # 3. Upright 7-lobed scallop shell back (y=2..19, x=4..27)
    hx, hy = 15.5, 18.5
    upright_rays = [
        (-3, 5.5, 11.2, 2.05),
        (-2, 8.2, 7.5, 2.15),
        (-1, 11.7, 5.1, 2.25),
        (0, 15.5, 4.2, 2.30),
        (1, 19.3, 5.1, 2.25),
        (2, 22.8, 7.5, 2.15),
        (3, 25.5, 11.2, 2.05),
    ]

    shell_mask = [[False] * w for _ in range(h)]
    shell_ray_info = {}
    for y in range(1, 20):
        for x in range(3, 29):
            scores = []
            for k, tx, ty, r_tip in upright_rays:
                d, t, side = dist_point_to_segment(x, y, hx, hy, tx, ty)
                radius = 1.15 + t * (r_tip - 1.15)
                score = radius - d
                scores.append((score, k, t, side, radius))
            scores.sort(key=lambda item: item[0], reverse=True)
            best = scores[0]
            second = scores[1]
            if best[0] >= 0.0 and y <= 19:
                shell_mask[y][x] = True
                shell_ray_info[(x, y)] = (best, second)

    # Add scrolled shell hinge ears (auricles) at base of upright shell (y=15..18)
    for y in range(15, 19):
        for x in (7, 8, 9, 22, 23, 24):
            if (y == 15 and x in (8, 9, 22, 23)) or (16 <= y <= 17) or (y == 18 and x in (8, 9, 22, 23)):
                shell_mask[y][x] = True

    for y in range(1, 20):
        for x in range(3, 29):
            if not shell_mask[y][x]:
                continue
            if is_border_4(shell_mask, x, y, w, h) and y < 18:
                put(img, x, y, marble[0])
                continue

            # Check 3/4 top bevel thickness just below the upper scalloped outline
            is_top_bevel = (not shell_mask[max(0, y - 1)][x]) or (not shell_mask[max(0, y - 2)][x] and y <= 12)
            if is_top_bevel and y <= 13:
                col = pearl[6] if x <= 14 else (marble[6] if x <= 21 else marble[5])
                put(img, x, y, col)
                continue

            if (x, y) not in shell_ray_info:
                # Hinge scroll ears
                put(img, x, y, marble[5] if x < 16 else marble[3])
                continue

            best, second = shell_ray_info[(x, y)]
            score1, k, t, side, radius = best
            score2 = second[0]
            diff = score1 - score2

            # Pearl umbo / hinge boss at bottom center of upright shell
            if y >= 16 and 13 <= x <= 18:
                col = pearl[6] if (x <= 15 and y == 16) else (marble[5] if x <= 16 else marble[3])
                put(img, x, y, col)
                continue

            if diff < 0.38 and t > 0.22:
                # Radial flute groove separating adjacent scallop lobes
                col = marble[2] if x < 18 else marble[1]
            else:
                # Per-rib 3D shading (left side of rib & left half of shell brighter)
                if side < -0.25:
                    col = pearl[6] if k <= 0 and t > 0.5 else (marble[6] if k <= 1 else marble[5])
                elif side <= 0.35:
                    col = marble[5] if k <= 0 else (marble[4] if k <= 2 else marble[3])
                else:
                    col = marble[4] if k <= -1 else (marble[3] if k <= 1 else marble[2])
            put(img, x, y, col)

    # 4. Matching shallow shell basin projecting forward (x=2..29, y=18..31)
    # 7-ray foreshortened top plane of shallow shell basin
    bhx, bhy = 15.5, 19.0
    basin_rays = [
        (-3, 4.2, 20.8, 1.85),
        (-2, 7.2, 23.3, 2.05),
        (-1, 11.2, 25.0, 2.20),
        (0, 15.5, 25.6, 2.25),
        (1, 19.8, 25.0, 2.20),
        (2, 23.8, 23.3, 2.05),
        (3, 26.8, 20.8, 1.85),
    ]

    top_basin_mask = [[False] * w for _ in range(h)]
    basin_ray_info = {}
    for y in range(18, 29):
        for x in range(2, 30):
            # Foreshorten y by 1.38x for crisp 3/4 horizontal shell projection
            fy = bhy + (y - bhy) * 1.38
            scores = []
            for k, tx, ty, r_tip in basin_rays:
                fty = bhy + (ty - bhy) * 1.38
                d, t, side = dist_point_to_segment(x, fy, bhx, bhy, tx, fty)
                radius = 1.35 + t * (r_tip - 1.35)
                scores.append((radius - d, k, t, side))
            scores.sort(key=lambda item: item[0], reverse=True)
            if scores[0][0] >= 0.0 and y >= 18:
                top_basin_mask[y][x] = True
                basin_ray_info[(x, y)] = (scores[0], scores[1])

    # Compute front rim y per column and build the sculpted underside belly mask (y down to 31)
    front_rim_y = {}
    back_rim_y = {}
    for x in range(2, 30):
        ys = [y for y in range(18, 29) if top_basin_mask[y][x]]
        if ys:
            back_rim_y[x] = min(ys)
            front_rim_y[x] = max(ys)

    full_basin_mask = [[top_basin_mask[y][x] for x in range(w)] for y in range(h)]
    belly_bot_y = {}
    for x, y_fr in front_rim_y.items():
        dx = abs(x - 15.5) / 13.5
        # Sculpted exterior shell thickness: 4px thick in front center, tapering to 1px at side wings
        extra = int(round(3.6 * max(0.0, 1.0 - (dx ** 1.7))))
        yb = y_fr + extra
        belly_bot_y[x] = yb
        for y in range(y_fr, yb + 1):
            full_basin_mask[y][x] = True

    for y in range(18, 32):
        for x in range(2, 30):
            if not full_basin_mask[y][x]:
                continue
            y_fr = front_rim_y[x]
            y_bk = back_rim_y[x]
            y_bb = belly_bot_y[x]

            # Outer silhouette outline of projecting basin
            if x == 2 or x == 29 or not full_basin_mask[y][x - 1] or not full_basin_mask[y][x + 1] or y == y_bb:
                put(img, x, y, marble[0])
                continue
            if y == y_bk:
                # Subtle crease where basin meets upright shell back
                put(img, x, y, marble[1] if 7 <= x <= 24 else marble[0])
                continue

            if y == y_fr:
                # Gleaming 3/4 scalloped front lip of the basin
                col = pearl[6] if x <= 14 else (marble[6] if x <= 21 else marble[5])
                put(img, x, y, col)
            elif y < y_fr:
                # Shallow concave shell basin interior (top plane!)
                best, second = basin_ray_info[(x, y)]
                score1, k, t, side = best
                diff = score1 - second[0]

                if score1 < 0.85:
                    # Inner rim bevel
                    col = marble[6] if x < 18 else marble[5]
                else:
                    # Concave bowl lighting: back-left shaded, right-front inner floor lit by top-left light
                    dx_norm = (x - 15.5) / 13.0
                    dy_norm = (y - 22.0) / 5.0
                    bowl_light = dx_norm * 0.55 + dy_norm * 0.65
                    if bowl_light < -0.25:
                        base_idx = 2
                    elif bowl_light < 0.12:
                        base_idx = 3
                    elif bowl_light < 0.42:
                        base_idx = 4
                    else:
                        base_idx = 5

                    # Radiating shallow shell ribs inside bowl
                    if diff < 0.36 and t > 0.28:
                        base_idx = max(2, base_idx - 1)
                    elif abs(side) < 0.45 and t > 0.35:
                        base_idx = min(6, base_idx + 1)

                    col = pearl[5] if (base_idx == 5 and x >= 15 and y >= 23) else marble[base_idx]
                put(img, x, y, col)
            else:
                # Sculpted ribbed exterior underside of projecting shell basin (y_fr < y < y_bb)
                best, second = basin_ray_info[(x, y_fr)]
                _, k, _, side = best
                diff = best[0] - second[0]
                if x <= 10:
                    base_idx = 5 if y == y_fr + 1 else 4
                elif x <= 17:
                    base_idx = 4 if y == y_fr + 1 else 3
                elif x <= 22:
                    base_idx = 3 if y == y_fr + 1 else 2
                else:
                    base_idx = 2 if y == y_fr + 1 else 1

                if diff < 0.4:
                    base_idx = max(1, base_idx - 1)
                elif side < -0.2:
                    base_idx = min(5, base_idx + 1)

                if y == y_bb - 1 and 11 <= x <= 21:
                    base_idx = max(1, base_idx - 1)
                put(img, x, y, marble[base_idx])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm standard Pillow availability if needed
    _ = ImageDraw

    sprites = [
        ("fa-crown-backed-settee", (48, 32), draw_crown_backed_settee()),
        ("fa-royal-hat-trunk", (32, 32), draw_royal_hat_trunk()),
        ("fa-pearl-shell-washstand", (32, 48), draw_pearl_shell_washstand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()