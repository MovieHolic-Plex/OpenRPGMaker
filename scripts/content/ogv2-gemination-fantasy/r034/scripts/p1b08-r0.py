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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is outside the locked palette")


def draw_tricorn_settee():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    cx = 23.5

    def y_base_fn(x):
        d = abs(x - cx)
        if d <= 17.5:
            return int(round(28.0 - 7.0 * ((d / 17.5) ** 1.25)))
        elif d <= 18.5:
            return 19
        elif d <= 19.5:
            return 17
        else:
            return 14

    def y_back_top_fn(x):
        d = abs(x - cx)
        return int(round(2.0 + 8.0 * ((d / 20.5) ** 1.85)))

    def y_brim_top_fn(x):
        d = abs(x - cx)
        return int(round(23.0 - 13.0 * ((d / 20.5) ** 0.88)))

    def y_seat_back_fn(x):
        d = abs(x - cx)
        return int(round(9.5 + 3.5 * ((d / 16.5) ** 1.55)))

    def y_seat_front_fn(x):
        d = abs(x - cx)
        return int(round(23.6 - 10.6 * ((d / 16.5) ** 1.12)))

    # 1. Grounded contact shadow beneath base & feet
    for x in range(5, 43):
        yb = y_base_fn(x)
        d = abs(x - cx)
        if d <= 17.5:
            put(img, x, yb + 1, asphalt[0])
            if d <= 15.5:
                put(img, x, yb + 2, pavement[0])
    draw.rectangle([5, 22, 10, 23], fill=pavement[0])
    draw.rectangle([6, 21, 9, 22], fill=asphalt[0])
    draw.rectangle([37, 22, 42, 23], fill=pavement[0])
    draw.rectangle([38, 21, 41, 22], fill=asphalt[0])
    draw.rectangle([20, 29, 27, 30], fill=pavement[0])
    draw.rectangle([21, 28, 26, 29], fill=asphalt[0])

    # 2. Three short turned dark-oak feet under the settee corners
    def draw_bun_foot(fx0, fy0, shaded=False):
        for dx in range(4):
            for dy in range(3):
                x, y = fx0 + dx, fy0 + dy
                if dx in (0, 3) or dy == 2:
                    put(img, x, y, wood[0])
                elif dx == 1:
                    put(img, x, y, wood[3] if shaded else wood[4])
                else:
                    put(img, x, y, wood[1] if shaded else wood[2])

    draw_bun_foot(6, 20, shaded=False)
    draw_bun_foot(38, 20, shaded=True)
    draw_bun_foot(22, 27, shaded=False)

    # 3. Back upturned black felt brim (Brim 1)
    for x in range(3, 45):
        yt = y_back_top_fn(x)
        yb_fill = min(16, y_base_fn(x))
        for y in range(yt, yb_fill + 1):
            if y == yt or x in (3, 44):
                col = kuro[0]
            elif y == yt + 1:
                if x < 18:
                    col = kuro[6] if 10 <= x <= 16 else kuro[5]
                elif x < 29:
                    col = kuro[4]
                else:
                    col = kuro[3]
            elif y == yt + 2:
                col = kuro[4] if x < 19 else (kuro[3] if x < 31 else kuro[2])
            else:
                depth = y - (yt + 2)
                if depth <= 2:
                    col = kuro[2] if x < 26 else kuro[3]
                elif depth <= 5:
                    col = kuro[1] if x < 24 else kuro[2]
                else:
                    col = kuro[1]
                if x in (23, 24) and yt + 2 < y < 10:
                    col = kuro[1] if x == 23 else kuro[3]
            put(img, x, y, col)

    # 4. Triangular red seat cushion (3/4 top plane)
    for x in range(7, 41):
        ys0 = y_seat_back_fn(x)
        ys1 = y_seat_front_fn(x)
        if ys0 > ys1:
            continue
        for y in range(ys0, ys1 + 1):
            if y == ys0:
                col = red[0]
            elif y == ys0 + 1:
                col = red[2] if x < 24 else red[1]
            elif y >= ys1 - 1:
                # Plump front cushion roll tucking into front brims
                if y == ys1:
                    col = red[1] if x > 24 else red[2]
                else:
                    col = red[5] if 14 <= x <= 23 else (red[4] if x < 29 else red[3])
            else:
                light_val = -0.55 * ((x - cx) / 16.0) - 0.45 * ((y - 15.0) / 7.0)
                if light_val > 0.24:
                    col = red[4]
                elif light_val > -0.15:
                    col = red[3]
                else:
                    col = red[2]
            put(img, x, y, col)

    # Subtle diagonal upholstery folds & button tufts on the triangular seat
    tufts = [(16, 13), (31, 13), (23, 17)]
    for tx, ty in tufts:
        put(img, tx, ty, red[0])
        put(img, tx - 1, ty, red[1])
        put(img, tx, ty - 1, red[1])
        put(img, tx - 1, ty - 1, red[5])
        put(img, tx + 1, ty, red[4])
        put(img, tx, ty + 1, red[2])

    for step in range(1, 5):
        put(img, 16 + step, 13 + (step // 2), red[2])
        put(img, 31 - step, 13 + (step // 2), red[1])

    # 5. Front-left (Brim 2) & front-right (Brim 3) upturned black felt brims
    for x in range(3, 45):
        yt = y_brim_top_fn(x)
        yb = y_base_fn(x)
        is_left = x <= 23
        d = abs(x - cx)

        # Inner rolled lip curling over the side edge of the red seat
        if 6 <= x <= 41 and d > 6.5:
            put(img, x, yt - 1, kuro[0])

        for y in range(yt, yb + 1):
            if x in (3, 44) or y == yb:
                col = kuro[0]
            elif y == yt:
                col = kuro[0] if d > 7.5 else yellow[0]
            elif y == yt + 1:
                if is_left:
                    col = kuro[6] if 6 <= x <= 15 else kuro[5]
                else:
                    col = kuro[4] if x <= 30 else kuro[3]
            else:
                frac = (y - (yt + 1)) / max(1.0, float(yb - yt - 1))
                if is_left:
                    if frac < 0.38:
                        col = kuro[4]
                    elif frac < 0.78:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                else:
                    if frac < 0.35:
                        col = kuro[2]
                    elif frac < 0.80:
                        col = kuro[1]
                    else:
                        col = kuro[0]
            put(img, x, y, col)

    # Tricorn corner pinch folds separating the 3 upturned brims
    for i in range(5):
        # Back-left corner pinch
        put(img, 4 + i, 10 + (i // 2), kuro[0])
        put(img, 4 + i, 11 + (i // 2), kuro[5])
        # Back-right corner pinch
        put(img, 43 - i, 10 + (i // 2), kuro[0])
        put(img, 43 - i, 11 + (i // 2), kuro[3])

    # Center prow seam where front-left and front-right brims meet
    for y in range(24, 28):
        put(img, 23, y, kuro[1])
        put(img, 24, y, kuro[0])

    # 6. Gleaming brass piping wrapping around the low front point
    for x in range(15, 33):
        d = abs(x - cx)
        yt = y_brim_top_fn(x)
        yb = y_base_fn(x)

        # Upper brass piping cord edging the dipped front rim around the low point
        put(img, x, yt - 1, yellow[0] if d <= 6.5 else red[0])
        if x < 21:
            top_brass = yellow[5] if 17 <= x <= 20 else yellow[4]
        elif x <= 25:
            top_brass = yellow[5] if x in (22, 23) else yellow[4]
        elif x <= 29:
            top_brass = yellow[3]
        else:
            top_brass = yellow[2]
        put(img, x, yt, top_brass)
        if d <= 5.5:
            put(img, x, yt + 1, yellow[3] if x <= 24 else yellow[2])
            put(img, x, yt + 2, kuro[1])
        else:
            put(img, x, yt + 1, yellow[0] if d <= 7.0 else kuro[4 if x < 24 else 3])

        # Lower brass piping trim framing the prow of the low front point
        if 17 <= x <= 30:
            if x in (17, 30):
                # Vertical end-turn connecting upper and lower brass piping around the point
                for py in range(yt + 1, yb):
                    put(img, x, py, yellow[3] if x == 17 else yellow[2])
                    put(img, x - 1 if x == 17 else x + 1, py, yellow[0])
            else:
                low_brass = yellow[4] if x <= 23 else (yellow[3] if x <= 26 else yellow[2])
                put(img, x, yb - 1, low_brass)
                put(img, x, yb, yellow[0])

    # Brass piping finial/knot right at the apex of the low front point
    put(img, 23, 25, yellow[5])
    put(img, 24, 25, yellow[3])
    put(img, 23, 26, yellow[4])
    put(img, 24, 26, yellow[2])

    return img


def draw_harbor_bass_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    cx = 15.5

    # 1. Soft stepped opaque contact shadow beneath feet and drum belly
    draw.rectangle([4, 29, 27, 30], fill=pavement[0])
    draw.rectangle([5, 28, 26, 29], fill=asphalt[0])
    put(img, 3, 29, pavement[0])
    put(img, 28, 29, pavement[0])
    put(img, 4, 30, (0, 0, 0, 0))
    put(img, 27, 30, (0, 0, 0, 0))
    for x in range(12, 20):
        put(img, x, 30, asphalt[0] if 13 <= x <= 18 else pavement[0])

    # 2. Two carved oak chock feet cradling the sideways drum
    # Left oak foot (x = 3..10, y = 23..29)
    for y in range(23, 30):
        for x in range(3, 11):
            if y == 23 and x > 6:
                continue
            if y == 24 and x > 8:
                continue
            if x == 3 or y == 29 or x == 10 or (y == 23 and x <= 6) or (y == 24 and x in (7, 8)):
                put(img, x, y, wood[0])
            elif y == 24 and 4 <= x <= 6:
                # 3/4 top step of left oak chock
                put(img, x, y, floorwood[5] if x == 4 else floorwood[4])
            elif y == 25 and 4 <= x <= 7:
                put(img, x, y, floorwood[4] if x <= 5 else floorwood[3])
            else:
                put(img, x, y, floorwood[3] if x <= 6 else floorwood[2])

    # Right oak foot (x = 21..28, y = 23..29)
    for y in range(23, 30):
        for x in range(21, 29):
            if y == 23 and x < 25:
                continue
            if y == 24 and x < 23:
                continue
            if x == 28 or y == 29 or x == 21 or (y == 23 and x >= 25) or (y == 24 and x in (23, 24)):
                put(img, x, y, wood[0])
            elif y == 24 and 25 <= x <= 27:
                # 3/4 top step of right oak chock
                put(img, x, y, floorwood[3] if x <= 26 else floorwood[2])
            elif y == 25 and 24 <= x <= 27:
                put(img, x, y, floorwood[2])
            else:
                put(img, x, y, floorwood[2] if x <= 24 else floorwood[1])

    # 3. Curved cylindrical drum barrel (3/4 top plane) with tarred hoops across top
    barrel_cell = [[None for _ in range(32)] for _ in range(32)]

    def is_hoop_s(s):
        return (0.16 <= s <= 0.39) or (0.58 <= s <= 0.81)

    steps = 260
    for i in range(steps + 1):
        s = i / float(steps)
        cy_s = 9.6 + 10.2 * s
        hoop = is_hoop_s(s)
        rx_s = 11.1 + 0.9 * s + (0.55 if hoop else 0.0)
        ry_s = 7.7 + 0.6 * s + (0.42 if hoop else 0.0)

        for y in range(1, 29):
            dy = (y - cy_s) / ry_s
            if abs(dy) > 1.0:
                continue
            for x in range(2, 30):
                dx = (x - cx) / rx_s
                if dx * dx + dy * dy <= 1.0:
                    barrel_cell[y][x] = (s, dx, dy, hoop)

    # Front face outer bounds check so barrel silhouette outlines accurately
    cy_front = 19.8
    rx_front = 12.0
    ry_front = 8.3

    def in_front_face(x, y):
        dx = (x - cx) / rx_front
        dy = (y - cy_front) / ry_front
        return (dx * dx + dy * dy) <= 1.0

    stave_angles = [-0.82, -0.52, -0.20, 0.14, 0.46, 0.76]

    for y in range(1, 29):
        for x in range(2, 30):
            cell = barrel_cell[y][x]
            if cell is None or in_front_face(x, y):
                continue
            s, dx, dy, hoop = cell

            is_outline = False
            for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx_p < 32 and 0 <= ny_p < 32):
                    is_outline = True
                    break
                if barrel_cell[ny_p][nx_p] is None and not in_front_face(nx_p, ny_p):
                    is_outline = True
                    break

            light = -0.62 * dx - 0.52 * dy

            if hoop:
                if is_outline:
                    col = kuro[0]
                else:
                    # Raised tarred hoop edges & glossy pitch sheen
                    in_h1 = 0.16 <= s <= 0.39
                    edge_dist = min(abs(s - 0.16), abs(s - 0.39)) if in_h1 else min(abs(s - 0.58), abs(s - 0.81))
                    if edge_dist < 0.038:
                        col = kuro[0] if dx > 0.25 else kuro[1]
                    elif light > 0.48:
                        col = kuro[5]
                    elif light > 0.26:
                        col = kuro[4]
                    elif light > -0.05:
                        col = kuro[2]
                    elif light > -0.35:
                        col = kuro[1]
                    else:
                        col = kuro[0]
            else:
                if is_outline:
                    col = wood[0]
                else:
                    is_stave_seam = any(abs(dx - sa) < 0.045 for sa in stave_angles)
                    near_hoop_shadow = (0.39 < s < 0.44) or (0.81 < s < 0.86)
                    if light > 0.46:
                        idx = 6
                    elif light > 0.22:
                        idx = 5
                    elif light > -0.08:
                        idx = 4
                    elif light > -0.34:
                        idx = 3
                    else:
                        idx = 2
                    if is_stave_seam or near_hoop_shadow:
                        idx = max(1, idx - 1)
                    col = wood[idx]

            put(img, x, y, col)

    # 4. Red front rim & taut cream hide stretched over it
    rx_hide = 9.3
    ry_hide = 5.9
    cy_hide = 19.9

    for y in range(10, 30):
        for x in range(2, 30):
            dx_f = (x - cx) / rx_front
            dy_f = (y - cy_front) / ry_front
            d_front = math.sqrt(dx_f * dx_f + dy_f * dy_f)
            if d_front > 1.0:
                continue

            dx_h = (x - cx) / rx_hide
            dy_h = (y - cy_hide) / ry_hide
            d_hide = math.sqrt(dx_h * dx_h + dy_h * dy_h)

            if d_hide > 1.0:
                # Red front counterhoop rim
                is_outer_edge = False
                for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    odx = (nx_p - cx) / rx_front
                    ody = (ny_p - cy_front) / ry_front
                    if odx * odx + ody * ody > 1.0:
                        is_outer_edge = True
                        break

                light = -0.60 * dx_f - 0.60 * dy_f
                if is_outer_edge:
                    col = red[0]
                elif d_hide < 1.13:
                    # Crisp bevel lip gripping the stretched cream hide
                    col = red[1] if light > 0.0 else red[0]
                else:
                    if light > 0.56:
                        col = red[5]
                    elif light > 0.25:
                        col = red[4]
                    elif light > -0.10:
                        col = red[3]
                    elif light > -0.42:
                        col = red[2]
                    else:
                        col = red[1]
                put(img, x, y, col)
            else:
                # Taut stretched cream hide
                light_h = -0.50 * dx_h - 0.58 * dy_h
                # Upper-left recessed shadow cast by the red front rim
                if d_hide > 0.84 and (dx_h < 0.25 and dy_h < 0.25):
                    col = cream[1] if (dx_h < -0.15 and dy_h < -0.15) else cream[2]
                elif d_hide > 0.90:
                    col = cream[2] if light_h > -0.2 else cream[1]
                else:
                    if light_h > 0.36:
                        col = cream[6]
                    elif light_h > 0.06:
                        col = cream[5]
                    elif light_h > -0.28:
                        col = cream[4]
                    else:
                        col = cream[3]
                put(img, x, y, col)

    # Subtle weathered beater strike-zone mottling at center of cream hide
    put(img, 15, 19, cream[4])
    put(img, 16, 20, cream[4])
    put(img, 14, 20, cream[5])

    # Small tarred hoop-clips clamping the hide around the red front rim
    clips = [(6, 15), (25, 15), (5, 22), (26, 22), (15, 12), (16, 27)]
    for cx_p, cy_p in clips:
        put(img, cx_p, cy_p, kuro[1])
        if cx_p <= 15:
            put(img, cx_p, cy_p - 1 if cy_p > 15 else cy_p + 1, kuro[4])
        else:
            put(img, cx_p, cy_p + 1 if cy_p < 25 else cy_p - 1, kuro[2])

    # Front lip notches on the two oak chocks gripping the lower drum flanks
    for x in (6, 7):
        put(img, x, 27, floorwood[4])
        put(img, x, 28, floorwood[3])
        put(img, x, 29, wood[0])
    for x in (24, 25):
        put(img, x, 27, floorwood[2])
        put(img, x, 28, floorwood[1])
        put(img, x, 29, wood[0])

    return img


def draw_papaya_split_crate():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    straw = PAL["straw"]
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath crate
    draw.rectangle([3, 29, 28, 30], fill=pavement[0])
    draw.rectangle([4, 28, 27, 29], fill=asphalt[0])
    put(img, 2, 29, pavement[0])
    put(img, 29, 29, pavement[0])
    put(img, 3, 30, (0, 0, 0, 0))
    put(img, 28, 30, (0, 0, 0, 0))

    # 2. Low slatted crate back rim, dark interior, and foreshortened 3/4 side walls
    # Back top rim
    for x in range(4, 28):
        put(img, x, 12, wood[0])
        put(img, x, 13, cedar[4] if x < 16 else cedar[3])

    # Dark crate interior cavity
    draw.polygon([(4, 14), (27, 14), (28, 27), (3, 27)], fill=darkwood[0])
    for y in (16, 20, 23):
        for x in range(5, 27):
            put(img, x, y, darkwood[1])

    # Foreshortened left side wall (3/4 perspective sloping from (4,13) to (2,18))
    for y in range(13, 29):
        if y <= 14:
            x_out, x_in = 4, 5
        elif y <= 16:
            x_out, x_in = 3, 4
        else:
            x_out, x_in = 2, 4

        put(img, x_out, y, wood[0])
        for x in range(x_out + 1, x_in + 1):
            if y in (13, 15, 17):
                put(img, x, y, cedar[5])
            elif y == 22:
                put(img, x, y, darkwood[0])
            elif y == 28:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, cedar[4] if y < 22 else cedar[3])

    # Foreshortened right side wall (sloping from (27,13) to (29,18))
    for y in range(13, 29):
        if y <= 14:
            x_in, x_out = 26, 27
        elif y <= 16:
            x_in, x_out = 27, 28
        else:
            x_in, x_out = 27, 29

        put(img, x_out, y, wood[0])
        for x in range(x_in, x_out):
            if y in (13, 15, 17):
                put(img, x, y, cedar[3])
            elif y == 22:
                put(img, x, y, darkwood[0])
            elif y == 28:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[3] if y < 22 else wood[2])

    # Packing straw wisps peeking inside the corners of the crate
    straw_pts = [(5, 17, straw[3]), (6, 18, straw[2]), (5, 19, straw[4]), (26, 17, straw[2]), (25, 18, straw[1])]
    for sx, sy, scol in straw_pts:
        put(img, sx, sy, scol)

    # 3. Two long green papaya halves standing cut-side forward
    def draw_papaya_half(y_top, y_bot, cx_top, cx_bot, right_side=False):
        h = float(y_bot - y_top)
        mask = {}

        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / h
            cx_t = cx_top + (cx_bot - cx_top) * t
            cap = math.sin(math.pi * max(0.03, min(0.97, t))) ** 0.34
            belly = 3.45 + 2.05 * math.exp(-(((t - 0.66) / 0.25) ** 2))
            hw = cap * belly

            x0 = int(math.ceil(cx_t - hw))
            x1 = int(math.floor(cx_t + hw))
            for x in range(x0, x1 + 1):
                mask[(x, y)] = (t, cx_t, hw)

        # Stem nub crowning the top of each green papaya half
        stem_x = int(round(cx_top))
        put(img, stem_x - 1, y_top - 1, foliage[0])
        put(img, stem_x, y_top - 1, straw[3] if not right_side else straw[2])
        put(img, stem_x + 1, y_top - 1, wood[0])

        for (x, y), (t, cx_t, hw) in mask.items():
            is_outline = False
            for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx_p, ny_p) not in mask:
                    is_outline = True
                    break

            dx_norm = (x - cx_t) / max(1.0, hw)

            if is_outline:
                put(img, x, y, foliage[0])
                continue

            # 3/4 rounded green skin dome at the top & green rind thickness on sides
            in_top_dome = (y < y_top + 3) or (y == y_top + 3 and abs(x - cx_t) > hw - 2.3)
            # Outer green rind border around the forward-facing cut plane
            left_rind_w = 1.85 if not right_side else 1.25
            right_rind_w = 1.25 if not right_side else 1.85
            on_side_rind = (x - (cx_t - hw) < left_rind_w) or ((cx_t + hw) - x < right_rind_w) or (y >= y_bot - 1)

            if in_top_dome or on_side_rind:
                light_g = -0.60 * dx_norm - 0.55 * (t - 0.35)
                if right_side:
                    light_g -= 0.14
                if light_g > 0.42:
                    col = foliage[6]
                elif light_g > 0.18:
                    col = foliage[5]
                elif light_g > -0.08:
                    col = foliage[4]
                elif light_g > -0.32:
                    col = foliage[3]
                else:
                    col = foliage[2] if light_g > -0.52 else foliage[1]
                put(img, x, y, col)
                continue

            # Broad black seed hollow in the lower-middle belly (t in 0.35..0.81)
            cut_cx = cx_t + (0.25 if not right_side else -0.25)
            in_cavity = False
            on_cavity_lip = False
            if 0.33 <= t <= 0.82:
                ct = (t - 0.33) / 0.49
                cav_hw = 0.75 + 1.55 * (math.sin(math.pi * ct) ** 0.62)
                if ct < 0.22:
                    cav_hw *= 0.78
                dist_c = abs(x - cut_cx)
                if dist_c <= cav_hw:
                    in_cavity = True
                elif dist_c <= cav_hw + 0.75 and 0.31 <= t <= 0.84:
                    on_cavity_lip = True

            if in_cavity:
                # Clustered black papaya seeds inside dark hollow
                seed_checker = ((x * 3 + y * 5) % 7)
                if seed_checker == 0 and abs(x - cut_cx) < 1.6 and y < y_bot - 5:
                    col = kuro[5]
                elif seed_checker in (1, 4):
                    col = kuro[2]
                elif seed_checker in (2, 5):
                    col = kuro[1]
                else:
                    col = kuro[0]
                put(img, x, y, col)
            else:
                # Ripe orange papaya cut flesh
                light_o = -0.52 * dx_norm - 0.48 * (t - 0.40)
                if right_side:
                    light_o -= 0.10
                if on_cavity_lip:
                    col = orange[1] if light_o < 0.1 else orange[2]
                elif y == y_top + 3 and dx_norm < 0.2:
                    col = yellow[4]
                elif light_o > 0.30:
                    col = orange[5]
                elif light_o > 0.02:
                    col = orange[4]
                elif light_o > -0.28:
                    col = orange[3]
                else:
                    col = orange[2]
                put(img, x, y, col)

    # Left papaya half (x = 5..15, y = 2..24) & Right papaya half (x = 16..26, y = 3..25)
    draw_papaya_half(y_top=2, y_bot=24, cx_top=9.5, cx_bot=10.2, right_side=False)
    draw_papaya_half(y_top=3, y_bot=25, cx_top=21.5, cx_bot=20.8, right_side=True)

    # Extra glistening wet seed highlights so both broad black seed hollows sparkle clearly
    seed_glints = [
        (9, 12, kuro[6]), (11, 14, kuro[4]), (10, 16, kuro[5]), (11, 17, kuro[4]),
        (20, 13, kuro[6]), (22, 15, kuro[4]), (20, 17, kuro[5]), (21, 18, kuro[4]),
    ]
    for gx, gy, gcol in seed_glints:
        put(img, gx, gy, gcol)

    # 4. Crate front corner posts, intact bottom slat, and broken upper front slat
    # Left front corner post (x = 3..5, y = 18..28)
    for y in range(18, 29):
        for x in range(3, 6):
            if y == 18:
                put(img, x, y, cedar[6] if x == 4 else (wood[0] if x == 3 else cedar[5]))
            elif y == 28 or x == 3:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, cedar[4] if x == 4 else wood[4])

    # Right front corner post (x = 26..28, y = 18..28)
    for y in range(18, 29):
        for x in range(26, 29):
            if y == 18:
                put(img, x, y, cedar[4] if x == 26 else (wood[0] if x == 28 else cedar[3]))
            elif y == 28 or x == 28:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[4] if x == 26 else wood[2])

    # Intact bottom front slat (x = 4..27, y = 25..28)
    for x in range(4, 28):
        put(img, x, 25, wood[0] if x in (4, 27) else (cedar[5] if x < 16 else cedar[3]))
        put(img, x, 26, cedar[4] if x < 15 else (cedar[3] if x < 22 else wood[4]))
        put(img, x, 27, wood[4] if x < 17 else wood[2])
        put(img, x, 28, wood[0])
    # Iron nails on bottom slat
    put(img, 5, 26, kuro[1])
    put(img, 26, 26, kuro[1])

    # Broken upper front slat:
    # Left snapped half sagging diagonally down-right from (x=4, y=19..21) to splintered end at x=14
    for x in range(4, 15):
        drop = int(round(0.32 * max(0, x - 5)))
        yt = 19 + drop
        if x <= 12:
            put(img, x, yt - 1, wood[0] if x > 5 else cedar[4])
            put(img, x, yt, cedar[5] if x < 10 else cedar[4])
            put(img, x, yt + 1, cedar[4] if x < 9 else cedar[3])
            put(img, x, yt + 2, wood[0])
        elif x == 13:
            # Jagged raw wood break
            put(img, x, yt, wood[0])
            put(img, x, yt + 1, cedar[6])
            put(img, x, yt + 2, cedar[5])
            put(img, x, yt + 3, wood[0])
        elif x == 14:
            put(img, x, yt + 1, cedar[6])
            put(img, x, yt + 2, wood[0])

    put(img, 5, 20, kuro[1])

    # Right snapped stub tilting slightly down-left from (x=27, y=19..21) to splintered end at x=20
    for x in range(20, 28):
        drop = int(round(0.24 * max(0, 26 - x)))
        yt = 19 + drop
        if x >= 22:
            put(img, x, yt - 1, wood[0] if x < 26 else wood[3])
            put(img, x, yt, cedar[4] if x < 24 else cedar[3])
            put(img, x, yt + 1, wood[4] if x < 25 else wood[3])
            put(img, x, yt + 2, wood[0])
        elif x == 21:
            put(img, x, yt, cedar[6])
            put(img, x, yt + 1, cedar[5])
            put(img, x, yt + 2, wood[0])
        elif x == 20:
            put(img, x, yt + 1, cedar[5])
            put(img, x, yt + 2, wood[0])

    put(img, 26, 20, kuro[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tricorn-settee", (48, 32), draw_tricorn_settee()),
        ("fa-harbor-bass-drum", (32, 32), draw_harbor_bass_drum()),
        ("fa-papaya-split-crate", (32, 32), draw_papaya_split_crate()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()