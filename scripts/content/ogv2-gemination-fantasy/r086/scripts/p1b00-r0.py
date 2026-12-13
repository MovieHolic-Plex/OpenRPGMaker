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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        set_px(img, x, y, color)


def point_in_poly(x, y, poly):
    px = x + 0.001
    py = y + 0.001
    inside = False
    n = len(poly)
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[(i + 1) % n]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
    return inside


def dist_to_seg(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def is_mask_border(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_kettle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cu = RAMPS["orange"]
    fe = RAMPS["kuro"]
    sh = RAMPS["ink"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    for y in range(25, 31):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.2) ** 2 + ((y - 27.6) / 2.6) ** 2
            if d <= 0.72:
                set_px(img, x, y, sh[0])
            elif d <= 1.0:
                set_px(img, x, y, sh[1])

    # 2. Squat copper kettle body (3/4 top-down ellipsoid)
    body_mask = [[False] * w for _ in range(h)]
    for y in range(8, 26):
        for x in range(6, 26):
            d = ((x - 15.5) / 10.1) ** 2 + ((y - 16.6) / 8.8) ** 2
            if d <= 1.0:
                body_mask[y][x] = True

    for y in range(8, 26):
        for x in range(6, 26):
            if not body_mask[y][x]:
                continue
            if is_mask_border(body_mask, x, y, w, h):
                set_px(img, x, y, cu[0])
                continue
            nx = (x - 15.5) / 9.8
            ny = (y - 15.2) / 8.5
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            # Top-left directional light
            lit = -0.56 * nx - 0.50 * ny + 0.66 * nz
            if lit > 0.78:
                col = cu[5]
            elif lit > 0.46:
                col = cu[4]
            elif lit > 0.12:
                col = cu[3]
            elif lit > -0.22:
                col = cu[2]
            else:
                col = cu[1]
            set_px(img, x, y, col)

    # Hammered copper specular cluster & rolled belly seam band
    for sx, sy in ((9, 13), (10, 13), (9, 14), (10, 14), (8, 15)):
        set_px(img, sx, sy, cu[5])

    for x in range(7, 25):
        curve = round(17.6 + 2.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 9.5) ** 2)))
        if body_mask[curve][x] and not is_mask_border(body_mask, x, curve, w, h):
            set_px(img, x, curve, cu[1] if x < 21 else cu[0])
        if curve + 1 < h and body_mask[curve + 1][x] and not is_mask_border(body_mask, x, curve + 1, w, h):
            set_px(img, x, curve + 1, cu[4] if x < 14 else (cu[3] if x < 20 else cu[2]))
        if x in (9, 13, 17, 21) and curve - 1 >= 0:
            set_px(img, x, curve - 1, cu[5] if x < 16 else cu[4])

    # 3. Blackened iron base cradling the squat copper kettle
    base_mask = [[False] * w for _ in range(h)]
    for x in range(6, 26):
        top_y = round(21.8 + 2.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.0) ** 2)))
        # 3 stout feet (left, front-center, right) with arched cutouts between
        if 6 <= x <= 9 or 22 <= x <= 25:
            bot_y = 28
        elif 13 <= x <= 18:
            bot_y = 29
        else:
            bot_y = 27
        for y in range(top_y, bot_y + 1):
            base_mask[y][x] = True

    for y in range(21, 30):
        for x in range(6, 26):
            if not base_mask[y][x]:
                continue
            if is_mask_border(base_mask, x, y, w, h):
                set_px(img, x, y, fe[0])
            else:
                top_y = round(21.8 + 2.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.0) ** 2)))
                if y == top_y + 1:
                    col = fe[4] if x < 13 else (fe[3] if x < 19 else fe[2])
                elif x < 12:
                    col = fe[3]
                elif x < 19:
                    col = fe[2]
                else:
                    col = fe[1]
                set_px(img, x, y, col)

    # Rivets & soot detail on blackened base feet
    set_px(img, 8, 26, fe[4])
    set_px(img, 15, 27, fe[4])
    set_px(img, 16, 27, fe[3])
    set_px(img, 23, 26, fe[3])
    set_px(img, 11, 26, fe[1])
    set_px(img, 20, 26, fe[0])

    # 4. Two flared whistle spouts pointing to opposite sides
    # Left flared spout (x = 1..7)
    left_spout = {
        7: (15, 18, [cu[1], cu[4], cu[3], cu[1]]),
        6: (14, 19, [cu[0], cu[5], cu[4], cu[3], cu[2], cu[0]]),
        5: (13, 18, [cu[0], cu[5], cu[4], cu[3], cu[2], cu[0]]),
        4: (13, 17, [cu[0], cu[4], cu[3], cu[2], cu[0]]),  # neck + whistle notch
        3: (12, 17, [cu[0], cu[5], cu[4], cu[3], cu[2], cu[0]]),
        2: (11, 18, [cu[0], cu[5], cu[4], cu[3], cu[3], cu[2], cu[1], cu[0]]),
        1: (11, 18, [cu[0], cu[4], cu[1], fe[0], fe[0], cu[2], cu[1], cu[0]]),
    }
    for x, (y0, y1, cols) in left_spout.items():
        for idx, y in enumerate(range(y0, y1 + 1)):
            set_px(img, x, y, cols[idx])
    set_px(img, 4, 14, fe[0])  # whistle steam slot

    # Right flared spout (x = 24..30)
    right_spout = {
        24: (15, 18, [cu[1], cu[3], cu[2], cu[1]]),
        25: (14, 19, [cu[0], cu[3], cu[2], cu[2], cu[1], cu[0]]),
        26: (13, 18, [cu[0], cu[4], cu[3], cu[2], cu[1], cu[0]]),
        27: (13, 17, [cu[0], cu[3], cu[2], cu[1], cu[0]]),  # neck + whistle notch
        28: (12, 17, [cu[0], cu[4], cu[3], cu[2], cu[1], cu[0]]),
        29: (11, 18, [cu[0], cu[4], cu[3], cu[2], cu[2], cu[1], cu[1], cu[0]]),
        30: (11, 18, [cu[0], cu[3], cu[1], fe[0], fe[0], cu[1], cu[1], cu[0]]),
    }
    for x, (y0, y1, cols) in right_spout.items():
        for idx, y in enumerate(range(y0, y1 + 1)):
            set_px(img, x, y, cols[idx])
    set_px(img, 27, 14, fe[0])  # whistle steam slot

    # 5. Oval lid on the 3/4 top plane (x = 10..21, y = 9..15)
    lid_mask = [[False] * w for _ in range(h)]
    for y in range(9, 16):
        for x in range(10, 22):
            if ((x - 15.5) / 5.7) ** 2 + ((y - 12.0) / 3.3) ** 2 <= 1.0:
                lid_mask[y][x] = True

    for y in range(9, 16):
        for x in range(10, 22):
            if not lid_mask[y][x]:
                continue
            if is_mask_border(lid_mask, x, y, w, h):
                set_px(img, x, y, cu[0] if (x + y < 27) else cu[1])
            else:
                d_in = ((x - 15.5) / 4.2) ** 2 + ((y - 12.0) / 2.1) ** 2
                if d_in > 1.0:
                    set_px(img, x, y, cu[5] if x < 16 and y < 13 else cu[3])
                else:
                    set_px(img, x, y, cu[4] if x < 16 else cu[3])

    # Lid center finial knob
    for kx in range(14, 18):
        for ky in range(10, 13):
            if (kx in (14, 17)) or (ky in (10, 12)):
                set_px(img, kx, ky, fe[0])
            else:
                set_px(img, kx, ky, fe[5] if kx == 15 else fe[3])
    set_px(img, 15, 10, fe[4])
    set_px(img, 18, 12, cu[1])

    # 6. High loop arching over the oval lid + riveted shoulder lugs
    # Left & right shoulder lugs
    for lx in range(7, 10):
        for ly in range(10, 13):
            set_px(img, lx, ly, fe[0] if (lx in (7, 9) or ly in (10, 12)) else fe[4])
    set_px(img, 8, 11, cu[5])

    for rx in range(22, 25):
        for ry in range(10, 13):
            set_px(img, rx, ry, fe[0] if (rx in (22, 24) or ry in (10, 12)) else fe[2])
    set_px(img, 23, 11, cu[4])

    # High arched loop posts & top grip (y = 2..10)
    # Left post
    for y in range(5, 11):
        set_px(img, 8, y, fe[0])
        set_px(img, 9, y, fe[4] if y > 6 else fe[5])
        set_px(img, 10, y, fe[0])
    # Right post
    for y in range(5, 11):
        set_px(img, 21, y, fe[0])
        set_px(img, 22, y, fe[3] if y < 7 else fe[2])
        set_px(img, 23, y, fe[0])
    # Upper curved shoulders of loop (y = 3..5)
    for px, py, col in (
        (9, 4, fe[0]), (10, 4, fe[5]), (11, 4, fe[3]),
        (10, 3, fe[0]), (11, 3, fe[5]),
        (10, 5, fe[2]), (11, 5, fe[0]),
        (22, 4, fe[0]), (21, 4, fe[3]), (20, 4, fe[2]),
        (21, 3, fe[0]), (20, 3, fe[3]),
        (21, 5, fe[1]), (20, 5, fe[0]),
    ):
        set_px(img, px, py, col)
    # Thick top grip bar (x = 12..19, y = 2..5)
    hline(img, 11, 20, 2, fe[0])
    hline(img, 12, 16, 3, fe[5])
    hline(img, 17, 19, 3, fe[4])
    hline(img, 12, 17, 4, fe[3])
    hline(img, 18, 19, 4, fe[2])
    hline(img, 12, 19, 5, fe[0])

    return img


def draw_oak_block(img, x0, y0, bw, bh, top_h):
    wd = RAMPS["wood"]
    x1 = x0 + bw - 1
    y1 = y0 + bh - 1
    ridge_y = y0 + top_h

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # 1px corner clip at top-left & top-right for hewn block silhouette
            if y == y0 and (x == x0 or x == x1):
                continue
            if y == y1 and (x == x0 or x == x1):
                continue
            is_edge = (
                x == x0
                or x == x1
                or y == y0
                or y == y1
                or (y == y0 + 1 and (x == x0 + 1 or x == x1 - 1))
                or (y == y1 - 1 and (x == x0 + 1 or x == x1 - 1))
            )
            if is_edge:
                set_px(img, x, y, wd[0])
            elif y < ridge_y:
                # 3/4 visible horizontal top plane
                if y == y0 + 1 and x < x0 + bw - 4:
                    col = wd[6]
                elif x > x1 - 4:
                    col = wd[4]
                else:
                    col = wd[5]
                set_px(img, x, y, col)
            elif y == ridge_y:
                # Front-top chamfer ridge
                col = wd[6] if x < x0 + (bw * 2) // 3 else wd[5]
                set_px(img, x, y, col)
            else:
                # Front face showing depth, cracks, and end/side grain shading
                if x >= x1 - 3:
                    col = wd[2] if y < y1 - 2 else wd[1]
                elif y == ridge_y + 1 and x < x0 + 8:
                    col = wd[4]
                elif y == y1 - 1:
                    col = wd[2] if x < x0 + bw // 2 else wd[1]
                else:
                    col = wd[3]
                set_px(img, x, y, col)

    # Wood grain streaks, knot, and check cracks
    hline(img, x0 + 3, x0 + 9, y0 + 2, wd[4])
    hline(img, x0 + 8, x0 + 14, y0 + 3, wd[6])
    hline(img, x0 + 11, x0 + 15, y0 + 4, wd[4])
    hline(img, x0 + 2, x0 + 7, ridge_y + 2, wd[2])
    hline(img, x0 + 9, x0 + 14, ridge_y + 3, wd[2])
    # Knot on front face
    kx, ky = x0 + 5, ridge_y + 3
    set_px(img, kx, ky, wd[1])
    set_px(img, kx - 1, ky, wd[2])
    set_px(img, kx + 1, ky, wd[2])
    set_px(img, kx, ky - 1, wd[4])
    # Vertical timber check crack
    vline(img, x1 - 5, ridge_y + 1, ridge_y + 3, wd[1])


def draw_anchor():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fe = RAMPS["kuro"]
    st = RAMPS["steel"]
    wd = RAMPS["wood"]
    sh = RAMPS["ink"]

    # 1. Ground contact shadows under blocks and overhanging anchor parts
    for y in range(14, 19):
        for x in range(24, 44):
            if 25 <= x <= 42 and 15 <= y <= 17:
                set_px(img, x, y, sh[0])
            elif 24 <= x <= 43 and 15 <= y <= 18 and not (x in (24, 43) and y == 18):
                set_px(img, x, y, sh[1])

    for y in range(25, 31):
        for x in range(7, 27):
            if 8 <= x <= 25 and 27 <= y <= 29:
                set_px(img, x, y, sh[0])
            elif 7 <= x <= 26 and 26 <= y <= 30 and not (x in (7, 26) and y == 30):
                set_px(img, x, y, sh[1])

    # Contact shadow under bent right fluke & overhanging left fluke
    for y in range(26, 31):
        for x in range(24, 38):
            d = ((x - 30.8) / 6.4) ** 2 + ((y - 28.0) / 2.2) ** 2
            if d <= 0.68:
                set_px(img, x, y, sh[0])
            elif d <= 1.0:
                set_px(img, x, y, sh[1])

    for x in range(3, 8):
        set_px(img, x, 20, sh[1])
    hline(img, 4, 7, 21, sh[0])

    # 2. Two 3/4 top-down oak blocks
    # Rear-right oak block (x=24..41, y=6..16)
    draw_oak_block(img, 24, 6, 18, 11, 5)
    # Front-left oak block (x=7..24, y=17..28)
    draw_oak_block(img, 7, 17, 18, 12, 5)

    # Precompute wood color lookup for darkening cast shadows onto oak blocks
    wd_idx = {wd[i]: i for i in range(len(wd))}

    def darken_oak(px, py, drop=2):
        if 0 <= px < w and 0 <= py < h:
            c = img.getpixel((px, py))
            if c in wd_idx and wd_idx[c] > 0:
                set_px(img, px, py, wd[max(1, wd_idx[c] - drop)])

    # Cast diagonal shadow of anchor shank & crown onto both oak blocks
    for y in range(6, 28):
        for x in range(7, 42):
            d_sh, _ = dist_to_seg(x, y, 38.0, 10.0, 17.5, 24.0)
            d_la, _ = dist_to_seg(x, y, 17.5, 24.0, 8.0, 18.0)
            d_st, _ = dist_to_seg(x, y, 32.0, 6.0, 39.5, 14.5)
            if min(d_sh, d_la) <= 2.7 or d_st <= 2.0:
                darken_oak(x, y, 2)

    # 3. Upper-left half of iron cross-stock (behind/into shank collar)
    stock_mask_a = [[False] * w for _ in range(h)]
    for y in range(2, 11):
        for x in range(29, 38):
            d, _ = dist_to_seg(x, y, 31.5, 4.5, 35.5, 8.8)
            d_ball = math.hypot(x - 31.0, y - 4.0)
            if d <= 1.65 or d_ball <= 2.15:
                stock_mask_a[y][x] = True

    for y in range(2, 11):
        for x in range(29, 38):
            if not stock_mask_a[y][x]:
                continue
            if is_mask_border(stock_mask_a, x, y, w, h):
                set_px(img, x, y, fe[0])
            else:
                set_px(img, x, y, fe[4] if (x + y < 37) else fe[2])
    set_px(img, 30, 3, fe[5])

    # 4. Heavy forged anchor ring at upper-right (x=38..46, y=4..11)
    ring_mask = [[False] * w for _ in range(h)]
    for y in range(3, 12):
        for x in range(37, 47):
            # Elliptical torus distance
            ang = math.atan2((y - 7.2) / 2.6, (x - 41.8) / 3.4)
            cx_r = 41.8 + 3.1 * math.cos(ang)
            cy_r = 7.2 + 2.3 * math.sin(ang)
            if math.hypot(x - cx_r, y - cy_r) <= 1.48:
                ring_mask[y][x] = True

    for y in range(3, 12):
        for x in range(37, 47):
            if not ring_mask[y][x]:
                continue
            if is_mask_border(ring_mask, x, y, w, h):
                set_px(img, x, y, fe[0])
            else:
                set_px(img, x, y, fe[4] if (y <= 7 and x <= 43) else fe[2])
    set_px(img, 40, 5, fe[5])
    set_px(img, 41, 5, fe[5])
    set_px(img, 44, 8, fe[1])

    # 5. Broad left fluke spread flat (3/4 top plane + 2px front thickness wall)
    fluke_l_top = [(9, 10), (14, 15), (10, 18), (6, 18), (2, 15)]
    fluke_l_mask = [[False] * w for _ in range(h)]
    top_plane_l = [[False] * w for _ in range(h)]
    for y in range(9, 22):
        for x in range(1, 16):
            if point_in_poly(x, y, fluke_l_top):
                fluke_l_mask[y][x] = True
                top_plane_l[y][x] = True
            elif (y - 1 >= 0 and point_in_poly(x, y - 1, fluke_l_top)) or (
                y - 2 >= 0 and point_in_poly(x, y - 2, fluke_l_top)
            ):
                fluke_l_mask[y][x] = True

    for y in range(9, 22):
        for x in range(1, 16):
            if not fluke_l_mask[y][x]:
                continue
            if is_mask_border(fluke_l_mask, x, y, w, h):
                set_px(img, x, y, fe[0])
            elif top_plane_l[y][x]:
                # Central ridge line from (7.5, 17.5) to (9.0, 10.5)
                spine_x = 7.5 + (17.5 - y) * (1.5 / 7.0)
                if abs(x - spine_x) < 0.65:
                    set_px(img, x, y, fe[5])
                elif x < spine_x:
                    set_px(img, x, y, fe[4] if y < 16 else fe[3])
                else:
                    set_px(img, x, y, fe[3] if y < 15 else fe[2])
            else:
                # 2px front slab thickness
                set_px(img, x, y, fe[1] if x > 7 else fe[2])
    set_px(img, 5, 14, fe[5])
    set_px(img, 6, 13, fe[5])

    # 6. Main iron anchor body: diagonal shank, heavy crown, left arm, right arm
    iron_mask = [[False] * w for _ in range(h)]
    for y in range(5, 28):
        for x in range(6, 41):
            d_shank, _ = dist_to_seg(x, y, 38.2, 8.0, 17.2, 22.2)
            d_crown = math.hypot(x - 17.2, y - 22.4)
            d_tip = math.hypot(x - 15.6, y - 23.8)
            d_larm1, _ = dist_to_seg(x, y, 17.2, 22.2, 11.5, 19.2)
            d_larm2, _ = dist_to_seg(x, y, 11.5, 19.2, 7.8, 15.5)
            d_rarm1, _ = dist_to_seg(x, y, 17.5, 22.4, 23.5, 24.8)
            d_rarm2, _ = dist_to_seg(x, y, 23.5, 24.8, 28.8, 25.2)
            if (
                d_shank <= 2.35
                or d_crown <= 2.95
                or d_tip <= 1.8
                or d_larm1 <= 2.15
                or d_larm2 <= 2.05
                or d_rarm1 <= 2.15
                or d_rarm2 <= 2.05
            ):
                iron_mask[y][x] = True

    # Perpendicular unit normal pointing toward top-left of diagonal shank
    ux, uy = -0.56, -0.83
    for y in range(5, 28):
        for x in range(6, 41):
            if not iron_mask[y][x]:
                continue
            if is_mask_border(iron_mask, x, y, w, h):
                # Merge smoothly into flat left fluke interior without cutting a harsh line across fluke top
                if top_plane_l[y][x] and y < 16:
                    set_px(img, x, y, fe[2])
                else:
                    set_px(img, x, y, fe[0])
                continue
            d_shank, _ = dist_to_seg(x, y, 38.2, 8.0, 17.2, 22.2)
            if d_shank <= 2.4:
                perp = (x - 27.7) * ux + (y - 15.1) * uy
                if perp > 0.45:
                    col = fe[5] if (x + y) % 5 == 0 else fe[4]
                elif perp > -0.35:
                    col = fe[3]
                else:
                    col = fe[2] if perp > -0.95 else fe[1]
            else:
                # Arms & crown shading
                d_rarm, _ = dist_to_seg(x, y, 17.5, 22.4, 28.8, 25.2)
                if d_rarm <= 2.2:
                    col = fe[4] if y <= 23 else (fe[3] if y == 24 else fe[1])
                else:
                    col = fe[4] if y <= 19 else (fe[3] if y <= 21 else fe[2])
            set_px(img, x, y, col)

    # Crown forged pin rivet
    set_px(img, 17, 22, fe[5])
    set_px(img, 18, 23, fe[1])

    # 7. Lower-right half of iron cross-stock (in front of shank)
    stock_mask_b = [[False] * w for _ in range(h)]
    for y in range(7, 16):
        for x in range(33, 42):
            d, _ = dist_to_seg(x, y, 35.0, 8.5, 39.0, 12.8)
            d_ball = math.hypot(x - 39.2, y - 13.0)
            if d <= 1.65 or d_ball <= 2.15:
                stock_mask_b[y][x] = True

    for y in range(7, 16):
        for x in range(33, 42):
            if not stock_mask_b[y][x]:
                continue
            if is_mask_border(stock_mask_b, x, y, w, h):
                if iron_mask[y][x] and x < 36 and y < 10:
                    set_px(img, x, y, fe[4])
                else:
                    set_px(img, x, y, fe[0])
            else:
                set_px(img, x, y, fe[4] if (y - x < -26) else (fe[3] if (y - x < -24) else fe[2]))
    set_px(img, 38, 12, fe[5])

    # 8. Bent right fluke folded sharply upward with bright hammered edge
    bent_poly = [(26, 24), (30, 16), (36, 17), (39, 21), (34, 27), (28, 26)]
    bent_mask = [[False] * w for _ in range(h)]
    for y in range(15, 29):
        for x in range(25, 41):
            if point_in_poly(x, y, bent_poly):
                bent_mask[y][x] = True

    for y in range(15, 29):
        for x in range(25, 41):
            if not bent_mask[y][x]:
                continue
            d_top, _ = dist_to_seg(x, y, 30.0, 16.3, 36.0, 17.3)
            d_right1, _ = dist_to_seg(x, y, 36.0, 17.3, 38.8, 21.0)
            d_right2, _ = dist_to_seg(x, y, 38.8, 21.0, 34.2, 26.8)
            d_edge = min(d_top, d_right1, d_right2)
            d_fold, _ = dist_to_seg(x, y, 26.2, 24.2, 33.5, 26.8)

            if is_mask_border(bent_mask, x, y, w, h):
                # Outline bright hammered steel edge with steel[0], rest of iron bend with kuro[0]
                set_px(img, x, y, st[0] if d_edge <= 1.6 else fe[0])
            elif d_edge <= 2.35:
                # Bright hammered steel edge with scalloped hammer-blow facets
                notch = (x * 3 + y * 5) % 4
                if d_edge <= 1.55:
                    col = st[6] if notch in (0, 1) else fe[7]
                else:
                    col = st[5] if notch in (0, 2) else fe[6]
                set_px(img, x, y, col)
            elif d_fold <= 1.7:
                # Deep bend crease shadow
                set_px(img, x, y, fe[1])
            else:
                # Bent upturned iron inner face with stress facets
                set_px(img, x, y, fe[3] if (x + y) % 3 == 0 else fe[2])

    # Explicit crisp bright hammered edge highlights along the upturned crest
    for hx, hy, hc in (
        (31, 17, st[6]), (32, 17, st[6]), (33, 18, fe[7]),
        (34, 18, st[6]), (35, 18, st[6]), (36, 19, st[5]),
        (37, 20, st[6]), (37, 21, st[6]), (36, 22, fe[7]),
        (36, 23, st[5]), (35, 24, st[6]), (34, 25, fe[6]),
        (28, 24, fe[0]), (29, 25, fe[0]), (30, 25, fe[1]),
    ):
        set_px(img, hx, hy, hc)

    return img


def draw_coach_lamps():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pn = RAMPS["cedar"]
    cu = RAMPS["orange"]
    fe = RAMPS["kuro"]
    am = RAMPS["yellow"]
    sh = RAMPS["ink"]

    # 1. Ground contact shadow under pine board
    hline(img, 3, 28, 29, sh[0])
    set_px(img, 2, 29, sh[1])
    set_px(img, 29, 29, sh[1])
    hline(img, 5, 26, 30, sh[1])

    # 2. Pine board in 3/4 top-down perspective (x=2..29, y=20..28)
    for y in range(20, 29):
        for x in range(2, 30):
            if (y in (20, 28)) and (x in (2, 29)):
                continue
            is_edge = (
                x == 2
                or x == 29
                or y == 20
                or y == 28
                or (y in (21, 27) and x in (2, 29))
            )
            if is_edge:
                set_px(img, x, y, pn[0])
            elif y <= 24:
                # Visible 3/4 top plane of pine board
                if y == 21 and x < 18:
                    col = pn[6]
                elif x > 24:
                    col = pn[4]
                else:
                    col = pn[5]
                set_px(img, x, y, col)
            elif y == 25:
                # Front-top chamfer ridge of pine plank
                col = pn[6] if x < 17 else pn[5]
                set_px(img, x, y, col)
            else:
                # Front plank face (y = 26..27)
                if y == 26:
                    col = pn[4] if x < 11 else pn[3]
                else:
                    col = pn[3] if x < 15 else pn[2]
                set_px(img, x, y, col)

    # Pine wood grain streaks & knots
    hline(img, 4, 8, 22, pn[6])
    hline(img, 25, 27, 23, pn[4])
    hline(img, 5, 11, 27, pn[2])
    hline(img, 18, 25, 26, pn[2])
    set_px(img, 14, 26, pn[2])
    set_px(img, 15, 27, pn[1])

    # Contact shadows of both lamps cast onto the pine board top plane
    for sx in range(7, 26):
        set_px(img, sx, 23, pn[2])
        set_px(img, sx, 24, pn[3] if sx < 16 else pn[2])
    set_px(img, 25, 22, pn[2])
    set_px(img, 26, 23, pn[3])

    # 3. Stout mounting arms projecting sideways (left x=1..5, right x=26..30)
    # Left mounting arm & vertical T-flange
    vline(img, 1, 13, 19, fe[0])
    for y, col in ((13, fe[0]), (14, fe[5]), (15, fe[4]), (16, fe[4]), (17, fe[2]), (18, fe[2]), (19, fe[0])):
        set_px(img, 2, y, col)
    for y, col in ((13, fe[0]), (14, fe[0]), (15, fe[5]), (16, fe[3]), (17, fe[1]), (18, fe[0]), (19, fe[0])):
        set_px(img, 3, y, col)
    for y, col in ((14, fe[0]), (15, fe[4]), (16, fe[3]), (17, fe[1]), (18, fe[0])):
        set_px(img, 4, y, col)
    for y, col in ((14, cu[0]), (15, cu[5]), (16, cu[3]), (17, cu[1]), (18, cu[0])):
        set_px(img, 5, y, col)

    # Right mounting arm & vertical T-flange
    for y, col in ((14, cu[0]), (15, cu[4]), (16, cu[2]), (17, cu[1]), (18, cu[0])):
        set_px(img, 26, y, col)
    for y, col in ((14, fe[0]), (15, fe[4]), (16, fe[2]), (17, fe[1]), (18, fe[0])):
        set_px(img, 27, y, col)
    for y, col in ((13, fe[0]), (14, fe[0]), (15, fe[3]), (16, fe[2]), (17, fe[1]), (18, fe[0]), (19, fe[0])):
        set_px(img, 28, y, col)
    for y, col in ((13, fe[0]), (14, fe[4]), (15, fe[3]), (16, fe[3]), (17, fe[1]), (18, fe[1]), (19, fe[0])):
        set_px(img, 29, y, col)
    vline(img, 30, 13, 19, fe[0])

    # 4. Two squat carriage lamp housings standing back to back (x=6..15 & x=16..25)
    # Left lamp frame & backplate (x=6..15, y=12..23)
    vline(img, 6, 13, 20, fe[0])
    vline(img, 7, 13, 17, fe[4])
    vline(img, 7, 18, 19, fe[3])
    vline(img, 14, 13, 19, fe[2])
    set_px(img, 14, 14, fe[4])  # backplate rivet
    set_px(img, 14, 18, fe[4])  # backplate rivet
    vline(img, 15, 13, 20, fe[0])  # central back-to-back seam
    hline(img, 7, 10, 19, fe[4])
    hline(img, 11, 13, 19, fe[3])
    hline(img, 7, 13, 20, fe[2])
    set_px(img, 14, 20, fe[1])

    # Left lamp squat pedestal base on pine board (y=21..23)
    for x, col in ((7, cu[0]), (8, cu[4]), (9, cu[4]), (10, cu[4]), (11, cu[3]), (12, cu[3]), (13, cu[2]), (14, cu[0])):
        set_px(img, x, 21, col)
    for x, col in ((7, fe[0]), (8, fe[3]), (9, fe[3]), (10, fe[3]), (11, fe[2]), (12, fe[2]), (13, fe[1]), (14, fe[0])):
        set_px(img, x, 22, col)
    hline(img, 8, 13, 23, fe[0])

    # Right lamp frame & backplate (x=16..25, y=12..23)
    vline(img, 16, 13, 20, fe[0])  # central back-to-back seam
    vline(img, 17, 13, 19, fe[3])
    set_px(img, 17, 14, fe[5])  # backplate rivet
    set_px(img, 17, 18, fe[5])  # backplate rivet
    vline(img, 24, 13, 17, fe[2])
    vline(img, 24, 18, 19, fe[1])
    vline(img, 25, 13, 20, fe[0])
    hline(img, 18, 20, 19, fe[3])
    hline(img, 21, 23, 19, fe[2])
    hline(img, 17, 23, 20, fe[1])
    set_px(img, 24, 20, fe[0])

    # Right lamp squat pedestal base on pine board (y=21..23)
    for x, col in ((17, cu[0]), (18, cu[3]), (19, cu[3]), (20, cu[3]), (21, cu[2]), (22, cu[2]), (23, cu[1]), (24, cu[0])):
        set_px(img, x, 21, col)
    for x, col in ((17, fe[0]), (18, fe[2]), (19, fe[2]), (20, fe[2]), (21, fe[1]), (22, fe[1]), (23, fe[1]), (24, fe[0])):
        set_px(img, x, 22, col)
    hline(img, 18, 23, 23, fe[0])

    # 5. Square amber panes (6x6 each: Left x=8..13, y=13..18; Right x=18..23, y=13..18)
    pane_grid = [
        [am[1], am[1], am[2], am[2], am[1], am[0]],
        [am[2], am[5], am[4], am[3], am[2], am[1]],
        [am[2], am[3], am[4], am[5], am[3], am[1]],
        [am[2], am[4], am[5], am[5], am[4], am[2]],
        [am[1], am[3], am[4], am[4], am[3], am[1]],
        [am[0], am[2], am[3], am[2], am[1], am[0]],
    ]
    for dy in range(6):
        for dx in range(6):
            set_px(img, 8 + dx, 13 + dy, pane_grid[dy][dx])
            set_px(img, 18 + dx, 13 + dy, pane_grid[dy][dx])

    # 6. Flared copper caps above square amber panes (3/4 tiered roof + wide upturned eaves)
    # Left flared copper cap (x=4..15, y=4..12)
    left_cap_rows = {
        4: (9, [cu[0], cu[0], cu[0], cu[0]]),
        5: (8, [cu[0], cu[5], cu[5], cu[4], cu[2], cu[0]]),
        6: (8, [cu[0], cu[3], cu[2], cu[2], cu[1], cu[0]]),
        7: (7, [cu[0], cu[5], cu[5], cu[4], cu[4], cu[3], cu[2], cu[0]]),
        8: (6, [cu[0], cu[5], cu[5], cu[4], cu[4], cu[4], cu[3], cu[2], cu[0]]),
        9: (5, [cu[0], cu[5], cu[5], cu[4], cu[4], cu[4], cu[3], cu[3], cu[2], cu[2], cu[0]]),
        10: (4, [cu[0], cu[5], cu[5], cu[4], cu[4], cu[4], cu[4], cu[3], cu[3], cu[2], cu[1], cu[0]]),
        11: (4, [cu[0], cu[4], cu[4], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[1], cu[0]]),
        12: (5, [cu[0]] * 11),
    }
    for y, (x_start, cols) in left_cap_rows.items():
        for i, col in enumerate(cols):
            set_px(img, x_start + i, y, col)

    # Right flared copper cap (x=16..27, y=4..12)
    right_cap_rows = {
        4: (19, [cu[0], cu[0], cu[0], cu[0]]),
        5: (18, [cu[0], cu[5], cu[4], cu[3], cu[1], cu[0]]),
        6: (18, [cu[0], cu[3], cu[2], cu[1], cu[1], cu[0]]),
        7: (17, [cu[0], cu[4], cu[4], cu[3], cu[3], cu[2], cu[1], cu[0]]),
        8: (17, [cu[0], cu[4], cu[4], cu[3], cu[3], cu[2], cu[2], cu[1], cu[0]]),
        9: (16, [cu[0], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[1], cu[1], cu[0]]),
        10: (16, [cu[0], cu[4], cu[4], cu[3], cu[3], cu[3], cu[2], cu[2], cu[2], cu[1], cu[1], cu[0]]),
        11: (16, [cu[0], cu[3], cu[3], cu[3], cu[2], cu[2], cu[2], cu[1], cu[1], cu[1], cu[1], cu[0]]),
        12: (16, [cu[0]] * 11),
    }
    for y, (x_start, cols) in right_cap_rows.items():
        for i, col in enumerate(cols):
            set_px(img, x_start + i, y, col)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giant-copper-whistle-kettle", (32, 32), draw_kettle()),
        ("fa-bent-iron-anchor", (48, 32), draw_anchor()),
        ("fa-copper-coach-lamps", (32, 32), draw_coach_lamps()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()