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
VALID_RGB = {
    (c[0], c[1], c[2])
    for ramp in RAMPS.values()
    for c in ramp
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse_mask(img, cx, cy, rx, ry, color):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_spring_leg(img, x0, x1, y_top, is_right=False):
    fol = RAMPS["foliage"]
    # 8-px tall low coiled spring leg with bulging green coils and pinched dark gaps
    for dy in range(8):
        y = y_top + dy
        if dy == 0:
            for x in range(x0, x1 + 1):
                c = fol[0] if (x == x0 or x == x1) else fol[1]
                put_px(img, x, y, c)
        elif dy in (1, 3, 5):
            # Bulging bright spring coil
            put_px(img, x0, y, fol[0])
            put_px(img, x1, y, fol[0])
            inner_w = x1 - x0 - 1
            for i in range(inner_w):
                x = x0 + 1 + i
                if not is_right:
                    if i == 0:
                        c = fol[5] if dy < 5 else fol[4]
                    elif i == 1:
                        c = fol[6] if dy == 1 else fol[5]
                    elif i == inner_w - 1:
                        c = fol[3] if dy < 5 else fol[2]
                    else:
                        c = fol[4]
                else:
                    if i == 0:
                        c = fol[4]
                    elif i == 1:
                        c = fol[5] if dy == 1 else fol[4]
                    else:
                        c = fol[2]
                put_px(img, x, y, c)
        elif dy in (2, 4):
            # Recessed narrow coil gap
            gx0 = x0 + 1
            gx1 = x1 - 1
            put_px(img, gx0, y, fol[0])
            put_px(img, gx1, y, fol[0])
            for x in range(gx0 + 1, gx1):
                c = fol[2] if x == gx0 + 1 else fol[1]
                put_px(img, x, y, c)
        elif dy == 6:
            # Foot pad ring
            put_px(img, x0, y, fol[0])
            put_px(img, x1, y, fol[0])
            for x in range(x0 + 1, x1):
                c = fol[4] if (x == x0 + 1 and not is_right) else fol[3] if x < x1 - 1 else fol[2]
                put_px(img, x, y, c)
        elif dy == 7:
            for x in range(x0 + 1, x1):
                put_px(img, x, y, fol[0])


def make_daisy_trampoline():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wht = RAMPS["white"]
    yel = RAMPS["yellow"]
    fol = RAMPS["foliage"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under the trampoline and 3 front spring legs
    fill_ellipse_mask(img, 15.5, 26.2, 11.8, 3.0, pav[0])
    fill_ellipse_mask(img, 15.5, 26.2, 8.8, 2.1, asp[0])
    for lx, ly, lrx in ((6.5, 26.8, 3.4), (15.5, 29.0, 4.1), (25.5, 26.8, 3.4)):
        fill_ellipse_mask(img, lx, ly, lrx, 1.6, pav[0])
        fill_ellipse_mask(img, lx, ly - 0.2, lrx - 0.9, 1.1, asp[0])

    # 2. Low green under-frame rim beneath the front petals
    for y in range(17, 22):
        for x in range(4, 28):
            dx = (x + 0.5 - 15.5) / 11.2
            dy = (y + 0.5 - 14.0) / 6.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.80:
                    put_px(img, x, y, fol[0])
                else:
                    put_px(img, x, y, fol[2] if x < 15 else fol[1])

    # 3. Three low green coiled spring legs beneath front rim
    draw_spring_leg(img, 4, 8, 19, is_right=False)
    draw_spring_leg(img, 23, 27, 19, is_right=True)
    draw_spring_leg(img, 13, 18, 21, is_right=False)

    # 4. Broad white daisy petal ring (10 broad petals in 3/4 perspective)
    cx, cy = 15.5, 10.0
    sy = 0.45
    n_petals = 10
    angles = [math.pi / 2.0 + k * (2.0 * math.pi / n_petals) for k in range(n_petals)]

    top_petal = [[False] * w for _ in range(h)]
    d1_grid = [[99.0] * w for _ in range(h)]
    d2_grid = [[99.0] * w for _ in range(h)]
    r_grid = [[99.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = (x + 0.5) - cx
            dy = ((y + 0.5) - cy) / sy
            r = math.hypot(dx, dy)
            r_grid[y][x] = r
            best1 = 99.0
            best2 = 99.0
            for a in angles:
                ca, sa = math.cos(a), math.sin(a)
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if u > 3.0:
                    dk = ((u - 10.1) / 4.45) ** 2 + (v / 3.22) ** 2
                    if dk < best1:
                        best2 = best1
                        best1 = dk
                    elif dk < best2:
                        best2 = dk
            d1_grid[y][x] = best1
            d2_grid[y][x] = best2
            if best1 <= 1.0 or r <= 10.2:
                top_petal[y][x] = True

    # Extrude petals downward by 3 px for plump 3/4 front face thickness
    front_petal = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not top_petal[y][x]:
                for k in (1, 2, 3):
                    if y - k >= 0 and top_petal[y - k][x]:
                        front_petal[y][x] = True
                        break

    all_petal = [[top_petal[y][x] or front_petal[y][x] for x in range(w)] for y in range(h)]

    def is_crease(px_x, px_y):
        r = r_grid[px_y][px_x]
        if r < 7.6:
            return False
        s1 = math.sqrt(max(0.0, d1_grid[px_y][px_x]))
        s2 = math.sqrt(max(0.0, d2_grid[px_y][px_x]))
        return abs(s1 - s2) < 0.14

    # Render front petal thickness face
    for y in range(h):
        for x in range(w):
            if front_petal[y][x]:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or not all_petal[ny][nx]:
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, wht[0])
                else:
                    src_y = y - 1 if top_petal[y - 1][x] else (y - 2 if y >= 2 and top_petal[y - 2][x] else y)
                    crease_above = is_crease(x, src_y)
                    shade_idx = 4 if x < 11 else (3 if x < 21 else 2)
                    if not top_petal[y - 1][x]:
                        shade_idx -= 1
                    if crease_above:
                        shade_idx -= 1
                    put_px(img, x, y, wht[max(1, min(5, shade_idx))])

    # Render top plane of white daisy petals
    for y in range(h):
        for x in range(w):
            if top_petal[y][x] and r_grid[y][x] > 7.55:
                is_outer = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or not all_petal[ny][nx]:
                        is_outer = True
                        break
                if is_outer:
                    put_px(img, x, y, wht[0])
                else:
                    dx = (x + 0.5) - cx
                    dy = ((y + 0.5) - cy) / sy
                    crease = is_crease(x, y)
                    front_lip = (y + 1 < h) and (not top_petal[y + 1][x])
                    if crease:
                        c = wht[3] if (dx + dy < 0) else wht[2]
                    elif front_lip:
                        c = wht[6] if x < 20 else wht[5]
                    else:
                        light = (-dx * 0.55 - dy * 0.45) / 14.0
                        crown_boost = 0.14 if d1_grid[y][x] < 0.34 else 0.0
                        val = light + crown_boost
                        if val > 0.12:
                            c = wht[6]
                        elif val > -0.22:
                            c = wht[5]
                        else:
                            c = wht[4]
                    put_px(img, x, y, c)

    # 5. Round yellow jumping mat stretched inside the petal ring
    for y in range(h):
        for x in range(w):
            r = r_grid[y][x]
            if r <= 7.55:
                dx = (x + 0.5) - cx
                dy = ((y + 0.5) - cy) / sy
                if r > 6.45:
                    # Dark yellow self-outline with subtle radial tension anchor ticks
                    ang = math.atan2(dy, dx)
                    phase = abs(math.cos(n_petals * 0.5 * (ang - math.pi / 2.0)))
                    if phase > 0.96 and r < 7.15:
                        put_px(img, x, y, yel[2])
                    else:
                        put_px(img, x, y, yel[0])
                else:
                    light = (-dx * 0.58 - dy * 0.42) / 6.5
                    # Recessed inner lip shadow on top-left under petal cushion
                    if r > 5.35 and (dx + dy) < -1.5:
                        c = yel[2]
                    else:
                        if light > 0.24 and r < 4.7:
                            c = yel[5]
                        elif light > -0.22:
                            c = yel[4]
                        elif light > -0.58:
                            c = yel[3]
                        else:
                            c = yel[2]
                        # Subtle inner concentric trampoline bounce-ring stitch
                        if 3.45 <= r <= 4.15 and ((x + y) % 2 == 0):
                            c = yel[3] if c in (yel[4], yel[5]) else yel[2]
                    put_px(img, x, y, c)

    return img


def make_cherry_pendulum_clock():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    aka = RAMPS["aka"]
    dkw = RAMPS["darkwood"]
    crm = RAMPS["cream"]
    ink = RAMPS["ink"]
    red = RAMPS["red"]
    fol = RAMPS["foliage"]
    pav = RAMPS["pavement"]

    # 1. Ground contact shadow
    fill_ellipse_mask(img, 15.5, 45.2, 12.6, 2.1, pav[0])
    fill_ellipse_mask(img, 15.5, 45.0, 10.2, 1.5, ink[0])

    # 2. Stepped cherrywood base plinth (y = 39..45, x = 5..26)
    for y in range(39, 46):
        for x in range(5, 27):
            # Arched cutout between bracket feet at y = 44..45
            if y >= 44 and 11 <= x <= 20:
                continue
            is_border = (
                x == 5 or x == 26 or y == 39 or y == 45
                or (y == 43 and 11 <= x <= 20)
                or (y >= 44 and x in (10, 21))
            )
            if is_border:
                if y == 39 and 7 <= x <= 24:
                    put_px(img, x, y, aka[2])
                else:
                    put_px(img, x, y, aka[0])
            elif y <= 41:
                # Visible 3/4 top ledge of base plinth
                if y == 41:
                    c = aka[6] if x < 17 else aka[5]
                else:
                    c = aka[5] if x < 18 else aka[4]
                put_px(img, x, y, c)
            else:
                # Front molded plinth face & feet
                if x < 10:
                    c = aka[4] if x < 8 else aka[3]
                elif x < 21:
                    c = aka[3]
                else:
                    c = aka[2] if x < 24 else aka[1]
                put_px(img, x, y, c)

    # 3. Slotted lower cherrywood trunk case (y = 25..39, x = 7..24)
    for y in range(25, 40):
        for x in range(7, 25):
            if 11 <= x <= 20 and 26 <= y <= 38:
                # Open pendulum slot with 3/4 interior left wall and bottom sill
                if y == 38:
                    put_px(img, x, y, aka[0])
                elif y == 37:
                    c = aka[4] if x < 16 else aka[3]
                    if x in (16, 17):
                        c = aka[2]  # subtle cast shadow under cherry pendulum
                    put_px(img, x, y, c)
                elif x == 11:
                    put_px(img, x, y, aka[2] if y > 26 else aka[1])
                elif x == 12 and y > 26:
                    put_px(img, x, y, aka[1])
                else:
                    # Deep dark interior recess
                    c = dkw[0] if (y < 29 or x < 14) else dkw[1]
                    put_px(img, x, y, c)
            else:
                # Cherrywood side pillars & frame
                if x == 7 or x == 24:
                    put_px(img, x, y, aka[0])
                elif (x == 10 or x == 21) and 26 <= y <= 38:
                    put_px(img, x, y, aka[0] if x == 10 else aka[4])
                elif y == 25 and 11 <= x <= 20:
                    put_px(img, x, y, aka[0])
                elif y == 39:
                    put_px(img, x, y, aka[1])
                else:
                    if x == 8:
                        c = aka[5] if (y % 5 != 0) else aka[4]
                    elif x == 9:
                        c = aka[4] if (y % 4 != 1) else aka[3]
                    elif x == 10:
                        c = aka[3]
                    elif x == 21:
                        c = aka[3]
                    elif x == 22:
                        c = aka[3] if (y % 5 == 2) else aka[2]
                    else:
                        c = aka[1] if (y % 4 == 0) else aka[2]
                    put_px(img, x, y, c)

    # 4. Single red cherry pendulum hanging inside the open slot
    stem_pts = [
        (15, 26, fol[2]),
        (15, 27, fol[3]),
        (16, 28, fol[4]),
        (16, 29, fol[4]),
        (16, 30, fol[5]),
    ]
    for sx, sy_pt, sc in stem_pts:
        put_px(img, sx, sy_pt, sc)

    cherry_rows = {
        30: {14: red[0], 15: red[3], 16: fol[3], 17: red[2], 18: red[0]},
        31: {13: red[0], 14: red[4], 15: red[5], 16: red[3], 17: red[3], 18: red[2], 19: red[0]},
        32: {13: red[0], 14: red[5], 15: crm[6], 16: red[4], 17: red[3], 18: red[1], 19: red[0]},
        33: {13: red[0], 14: red[4], 15: red[4], 16: red[3], 17: red[2], 18: red[1], 19: red[0]},
        34: {13: red[0], 14: red[3], 15: red[3], 16: red[2], 17: red[2], 18: red[1], 19: red[0]},
        35: {14: red[0], 15: red[2], 16: red[2], 17: red[1], 18: red[0]},
        36: {15: red[0], 16: red[0], 17: red[0]},
    }
    for cy_row, cols in cherry_rows.items():
        for cx_col, col in cols.items():
            put_px(img, cx_col, cy_row, col)

    # 5. Forked cherrywood upper case with clear 3/4 top planes (y = 2..25)
    left_horn_spans = {
        2: (6, 9),
        3: (5, 10),
        4: (5, 10),
        5: (4, 11),
        6: (4, 11),
        7: (4, 11),
        8: (4, 11),
        9: (4, 10),
        10: (4, 10),
        11: (4, 10),
        12: (4, 10),
        13: (4, 10),
        14: (4, 10),
        15: (4, 10),
        16: (4, 10),
        17: (4, 10),
        18: (4, 10),
        19: (5, 11),
        20: (5, 12),
        21: (6, 13),
        22: (6, 15),
    }

    upper_mask = [[False] * w for _ in range(h)]
    top_plane_mask = [[False] * w for _ in range(h)]

    # Left and right fork horns
    for y, (xl, xr) in left_horn_spans.items():
        for x in range(xl, xr + 1):
            upper_mask[y][x] = True
            if y <= 10:
                top_plane_mask[y][x] = True
        rxl, rxr = 31 - xr, 31 - xl
        for x in range(rxl, rxr + 1):
            upper_mask[y][x] = True
            if y <= 10:
                top_plane_mask[y][x] = True

    # Central cylindrical dial drum hood (y = 5..12 top barrel plane, y = 12..23 front housing)
    for y in range(5, 23):
        drum_half = 5 if y == 5 else 6
        xl = 16 - drum_half
        xr = 15 + drum_half
        for x in range(xl, xr + 1):
            upper_mask[y][x] = True
            if y <= 12:
                top_plane_mask[y][x] = True

    # Carved fork junction / waist collar (y = 23..25, x = 6..25)
    for y in range(23, 26):
        for x in range(6, 26):
            upper_mask[y][x] = True
            if y == 23 and (x <= 8 or x >= 23):
                top_plane_mask[y][x] = True

    for y in range(2, 26):
        for x in range(w):
            if not upper_mask[y][x]:
                continue
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny == 26 and 7 <= nx <= 24:
                    continue
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not upper_mask[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                put_px(img, x, y, aka[0])
                continue

            if top_plane_mask[y][x]:
                # Join seam between fork branches and central dial barrel hood
                if x in (10, 21) and 6 <= y <= 10:
                    put_px(img, x, y, aka[2] if x == 10 else aka[1])
                elif not top_plane_mask[y + 1][x]:
                    # Crisp front brow highlight edge separating top plane from front face
                    put_px(img, x, y, aka[6] if x < 19 else aka[5])
                else:
                    if x < 11:
                        c = aka[6] if (x <= 7 and y <= 7) else aka[5]
                    elif x <= 20:
                        # Curved cylindrical barrel hood shading
                        c = aka[6] if x < 14 else (aka[5] if x < 18 else aka[4])
                    else:
                        c = aka[5] if x < 24 else aka[4]
                    put_px(img, x, y, c)
            else:
                # Front face of forked cherrywood arms & waist collar
                if y == 24:
                    c = aka[5] if x < 13 else (aka[4] if x < 20 else aka[3])
                elif y == 25:
                    c = aka[2] if x >= 18 else aka[3]
                else:
                    if x < 16:
                        if x <= 6:
                            c = aka[5] if (y % 4 != 0) else aka[4]
                        elif x <= 8:
                            c = aka[4] if (y % 5 != 2) else aka[3]
                        else:
                            c = aka[3]
                    else:
                        if x >= 25:
                            c = aka[1]
                        elif x >= 23:
                            c = aka[2] if (y % 4 != 1) else aka[1]
                        else:
                            c = aka[3] if x == 21 else aka[2]
                put_px(img, x, y, c)

    # 6. Plain round dial with two dark hands (centered at 15.5, 17.5)
    dcx, dcy = 15.5, 17.5
    for y in range(11, 24):
        for x in range(9, 23):
            dx = (x + 0.5) - dcx
            dy = (y + 0.5) - dcy
            d = math.hypot(dx, dy)
            if d <= 5.6:
                if d > 4.75:
                    # Recessed cherrywood bezel cradling the dial
                    c = aka[1] if (dx + dy < 0) else (aka[4] if dx + dy > 2.0 else aka[2])
                    put_px(img, x, y, c)
                elif d > 3.95:
                    # Dial material self-outline
                    put_px(img, x, y, crm[0] if (dx + dy < 1.5) else crm[1])
                else:
                    # Plain cream dial interior with subtle bezel overhang shading
                    if dx + dy < -2.3:
                        c = crm[4]
                    elif dx + dy > 1.2:
                        c = crm[6]
                    else:
                        c = crm[5]
                    put_px(img, x, y, c)

    # Two dark clock hands: 12 o'clock minute hand & 3 o'clock hour hand
    for hy in range(14, 19):
        put_px(img, 15, hy, ink[0])
    put_px(img, 16, 18, ink[0])
    put_px(img, 17, 18, ink[0])
    put_px(img, 18, 18, ink[1])

    return img


def draw_acorn_pocket(img, cx, cy, corner):
    ced = RAMPS["cedar"]
    dkw = RAMPS["darkwood"]
    mos = RAMPS["moss"]

    is_front = "front" in corner
    is_left = "left" in corner

    # For front corners, draw the 3D cross-hatched scaly acorn-cup bowl hanging down first
    if is_front:
        icx = int(round(cx))
        bowl_rows = [
            (15, 4),
            (16, 4),
            (17, 3),
            (18, 3),
            (19, 2),
            (20, 1),
        ]
        for y, hw in bowl_rows:
            xl, xr = icx - hw, icx + hw
            for x in range(xl, xr + 1):
                if x == xl or x == xr or y == 20:
                    put_px(img, x, y, ced[0])
                else:
                    checker = (x + y) % 2 == 0
                    rel = x - icx
                    if rel < 0:
                        c = ced[5] if checker else ced[3]
                    elif rel == 0:
                        c = ced[4] if checker else ced[2]
                    else:
                        c = ced[3] if checker else ced[1]
                    put_px(img, x, y, c)
        # Tiny woody acorn-cap bottom stem tip
        put_px(img, icx, 21, ced[0])

    # Top plane scaly acorn-cup pocket rim & dark pocket opening toward the moss felt
    rx, ry = 4.35, 3.05
    hcx = cx + (0.9 if is_left else -0.9)
    hcy = cy + (0.55 if not is_front else -0.55)

    for y in range(int(cy - 4), int(cy + 5)):
        for x in range(int(cx - 5), int(cx + 6)):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Check if pixel is in the open pocket throat facing the moss table corner
                tx = (x + 0.5 - cx) * (1.0 if is_left else -1.0)
                ty = (y + 0.5 - cy) * (1.0 if not is_front else -1.0)
                in_throat = (tx > 1.35 and ty > 0.45)

                hdx = (x + 0.5 - hcx) / 2.15
                hdy = (y + 0.5 - hcy) / 1.55
                hd = hdx * hdx + hdy * hdy

                if hd <= 1.0:
                    put_px(img, x, y, dkw[0] if hd < 0.68 else ced[1])
                elif in_throat:
                    if 9 <= x <= 38 and 7 <= y <= 12:
                        put_px(img, x, y, mos[0] if tx < 2.8 else mos[1])
                elif d > 0.68:
                    put_px(img, x, y, ced[0])
                else:
                    checker = (x + y) % 2 == 0
                    light = -(x + 0.5 - cx) * 0.16 - (y + 0.5 - cy) * 0.20
                    if light > 0.15:
                        c = ced[6] if checker else ced[4]
                    elif light > -0.25:
                        c = ced[5] if checker else ced[3]
                    else:
                        c = ced[4] if checker else ced[2]
                    put_px(img, x, y, c)


def draw_berry_ball(img, x0, y0, ramp):
    mos = RAMPS["moss"]
    # Soft drop shadow on the moss billiard felt
    put_px(img, x0 + 3, y0 + 3, mos[0])
    put_px(img, x0 + 2, y0 + 4, mos[0])
    put_px(img, x0 + 3, y0 + 4, mos[1])

    hi = ramp[-1]
    lt = ramp[-2]
    md = ramp[-3]
    sh = ramp[1]
    ol = ramp[0]

    ball_px = [
        (1, 0, sh), (2, 0, sh),
        (0, 1, sh), (1, 1, hi), (2, 1, lt), (3, 1, ol),
        (0, 2, ol), (1, 2, lt), (2, 2, md), (3, 2, ol),
        (1, 3, ol), (2, 3, ol),
    ]
    for dx, dy, col in ball_px:
        put_px(img, x0 + dx, y0 + dy, col)


def make_acorn_billiard_table():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wod = RAMPS["wood"]
    mos = RAMPS["moss"]
    crm = RAMPS["cream"]
    kin = RAMPS["kinari"]
    asp = RAMPS["asphalt"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under legs and low table frame
    fill_ellipse_mask(img, 23.5, 28.0, 21.2, 2.7, pav[0])
    fill_ellipse_mask(img, 23.5, 27.8, 17.5, 1.9, asp[0])
    for lx in (7.0, 40.0):
        fill_ellipse_mask(img, lx, 28.8, 4.5, 1.7, pav[0])
        fill_ellipse_mask(img, lx, 28.6, 3.3, 1.2, asp[0])

    # 2. Rear bark legs peeking beneath the apron for 3/4 depth
    for lx0, lx1 in ((11, 14), (33, 36)):
        for y in range(23, 27):
            for x in range(lx0, lx1 + 1):
                if x == lx0 or x == lx1 or y == 26:
                    put_px(img, x, y, wod[0])
                else:
                    put_px(img, x, y, wod[2] if x == lx0 + 1 else wod[1])

    # 3. Recessed carved bark apron under front rail (y = 20..23, x = 6..41)
    for y in range(20, 24):
        for x in range(6, 42):
            if y == 23 or x == 6 or x == 41:
                put_px(img, x, y, wod[0])
            else:
                # Subtle mossy tufts clinging to the underside bark skirt
                if y == 21 and x in (15, 16, 23, 24, 25, 31):
                    put_px(img, x, y, mos[1] if x % 2 == 0 else mos[2])
                else:
                    c = wod[2] if (y == 21 and (x % 5 != 0)) else wod[1]
                    put_px(img, x, y, c)

    # 4. Low chunky bark stump legs at front corners (y = 21..29)
    for lx0, lx1, is_right in ((4, 10, False), (37, 43, True)):
        for y in range(21, 30):
            xl = lx0 + (1 if y == 29 else 0)
            xr = lx1 - (1 if y == 29 else 0)
            for x in range(xl, xr + 1):
                if x == xl or x == xr or y == 29:
                    put_px(img, x, y, wod[0])
                else:
                    rel = x - lx0
                    fissure = ((x * 3 + y) % 7 == 0)
                    if not is_right:
                        base_i = 5 if rel <= 2 else (4 if rel <= 4 else 2)
                    else:
                        base_i = 4 if rel <= 2 else (3 if rel <= 4 else 1)
                    if fissure:
                        base_i = max(1, base_i - 2)
                    put_px(img, x, y, wod[base_i])

    # 5. Front vertical face of the broad bark rail (y = 16..20, x = 3..44)
    for y in range(16, 21):
        for x in range(3, 45):
            if x == 3 or x == 44 or y == 20:
                put_px(img, x, y, wod[0])
            elif y == 16:
                # Crisp front-top bark edge highlight
                c = wod[6] if x < 18 else (wod[5] if x < 34 else wod[4])
                if x % 8 == 3:
                    c = wod[3]
                put_px(img, x, y, c)
            else:
                bark_crack = ((x + y * 2) % 9 == 0) or (y == 18 and x % 11 in (4, 5))
                if bark_crack:
                    c = wod[1] if x > 26 else wod[2]
                else:
                    if x < 18:
                        c = wod[4] if y < 19 else wod[3]
                    elif x < 34:
                        c = wod[3]
                    else:
                        c = wod[2]
                put_px(img, x, y, c)

    # 6. Broad bark rails on top plane (y = 3..15, x = 3..44)
    for y in range(3, 16):
        for x in range(3, 45):
            if 9 <= x <= 38 and 7 <= y <= 12:
                continue
            if y == 3 or x == 3 or x == 44:
                put_px(img, x, y, wod[0])
            elif (y == 6 and 8 <= x <= 39) or (x == 8 and 6 <= y <= 13):
                # Inner top/left bark rail overhang border
                put_px(img, x, y, wod[0] if (y == 6 and x % 4 != 0) else wod[2])
            elif y == 13 and 9 <= x <= 38:
                # Lit inner lip of front bark rail
                put_px(img, x, y, wod[5] if x < 28 else wod[4])
            elif x == 39 and 7 <= y <= 12:
                # Lit inner lip of right bark rail facing top-left light
                put_px(img, x, y, wod[5] if y < 10 else wod[4])
            else:
                grain = ((x * 2 + y * 5) % 11 == 0) or ((x - y * 3) % 13 == 0)
                if y <= 5 or x <= 7:
                    c = wod[3] if grain else (wod[6] if (x + y < 26) else wod[5])
                else:
                    c = wod[2] if grain else (wod[5] if x < 26 else wod[4])
                put_px(img, x, y, c)

    # 7. Open moss-green billiard felt top (x = 9..38, y = 7..12)
    rng = random.Random(2026)
    for y in range(7, 13):
        for x in range(9, 39):
            if y == 7:
                # Cast shadow under back bark rail
                c = mos[0] if x in (9, 10, 38) else mos[1]
            elif x == 9:
                # Cast shadow under left bark rail
                c = mos[1]
            elif y == 12 or x == 38:
                c = mos[2]
            else:
                light = -(x - 23.5) * 0.04 - (y - 9.5) * 0.16
                tuft = rng.random()
                if light > 0.25:
                    c = mos[5] if tuft > 0.80 else mos[4]
                elif light > -0.25:
                    c = mos[4] if tuft > 0.42 else mos[3]
                else:
                    c = mos[3] if tuft > 0.35 else mos[2]
            put_px(img, x, y, c)

    # 8. Four scaly golden-tan acorn-cup corner pockets
    draw_acorn_pocket(img, 6.0, 5.5, "back-left")
    draw_acorn_pocket(img, 41.0, 5.5, "back-right")
    draw_acorn_pocket(img, 6.0, 13.5, "front-left")
    draw_acorn_pocket(img, 41.0, 13.5, "front-right")

    # 9. Two pale berry balls resting on the open moss-green top
    draw_berry_ball(img, 16, 7, crm)
    draw_berry_ball(img, 28, 8, kin)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-daisy-trampoline", (32, 32), make_daisy_trampoline()),
        ("fa-cherry-pendulum-clock", (32, 48), make_cherry_pendulum_clock()),
        ("fa-acorn-billiard-table", (48, 32), make_acorn_billiard_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()