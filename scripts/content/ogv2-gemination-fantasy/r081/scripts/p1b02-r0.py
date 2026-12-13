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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    hex_to_rgb(c)
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def is_boundary(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_copper_cymbal_pair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    wood = RAMP["wood"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]

    # 1. Soft opaque floor contact shadow under the wooden cradle
    hline(img, 4, 27, 27, pave[0])
    hline(img, 3, 28, 28, pave[0])
    hline(img, 5, 26, 28, ink[0])
    hline(img, 5, 26, 29, pave[0])
    hline(img, 8, 23, 29, ink[0])

    # 2. Rear wooden cradle rail & back cheek posts (behind the cymbals)
    rect(img, 4, 18, 8, 21, wood[0])
    hline(img, 5, 7, 19, wood[4])
    hline(img, 5, 7, 20, wood[2])

    rect(img, 23, 18, 27, 21, wood[0])
    hline(img, 24, 26, 19, wood[3])
    hline(img, 24, 26, 20, wood[1])

    hline(img, 8, 23, 19, wood[0])
    hline(img, 8, 23, 20, wood[1])

    # 3. Back cymbal: golden-bronze crescent peeking above & slightly right
    cx_b, cy_b, rx_b, ry_b = 16.5, 12.6, 10.8, 9.7
    back_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            val = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
            if val <= 1.0:
                back_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not back_mask[y][x]:
                continue
            if is_boundary(back_mask, x, y, w, h):
                put(img, x, y, yellow[0])
            else:
                dx = (x - cx_b) / rx_b
                dy = (y - cy_b) / ry_b
                r = math.hypot(dx, dy)
                lit = -(dx * 0.65 + dy * 0.75)
                if r > 0.80 and lit > 0.25:
                    col = yellow[5]
                elif lit > 0.35 or (r > 0.75 and dy < -0.35):
                    col = yellow[4]
                elif lit > -0.10:
                    col = yellow[3]
                elif lit > -0.45:
                    col = yellow[2]
                else:
                    col = yellow[1]
                put(img, x, y, col)

    # 4. Front cymbal: broad bronze disc with lower rim thickness & raised central dome
    cx_f, cy_f, rx_f, ry_f = 15.5, 15.6, 11.3, 9.3
    face_mask = [[False] * w for _ in range(h)]
    full_cymbal_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            v_face = ((x - cx_f) / rx_f) ** 2 + ((y - cy_f) / ry_f) ** 2
            v_rim = ((x - cx_f) / rx_f) ** 2 + ((y - (cy_f + 1.0)) / ry_f) ** 2
            if v_face <= 1.0:
                face_mask[y][x] = True
                full_cymbal_mask[y][x] = True
            elif v_rim <= 1.0 and y >= 16:
                full_cymbal_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not full_cymbal_mask[y][x]:
                continue
            if is_boundary(full_cymbal_mask, x, y, w, h):
                put(img, x, y, orange[0])
            elif not face_mask[y][x]:
                # Visible 3/4 bronze thickness edge along lower rim
                put(img, x, y, orange[2] if x < 14 else orange[1])
            else:
                dx = (x - cx_f) / rx_f
                dy = (y - cy_f) / ry_f
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                tl = -(dx * 0.70 + dy * 0.71)
                # Anisotropic spun-bronze sheen lobes (strong top-left, subtle bottom-right)
                sheen = math.cos(2.0 * (ang + 2.35))
                score = tl * 0.72 + sheen * 0.36

                # Subtle concentric turned lathe rings
                ring_offset = 0.0
                if 0.63 <= r <= 0.70:
                    ring_offset = -0.14 if ((x + y) % 2 == 0) else 0.12
                elif 0.83 <= r <= 0.89:
                    ring_offset = 0.14

                s = score + ring_offset
                if s > 0.72 and tl > 0.25:
                    col = orange[5] if (x + y) % 2 == 0 else yellow[4]
                elif s > 0.38:
                    col = orange[4]
                elif s > 0.04:
                    col = orange[3]
                elif s > -0.32:
                    col = yellow[2] if (sheen > 0.3 and r > 0.48) else orange[2]
                else:
                    col = orange[1]
                put(img, x, y, col)

    # Raised central dome (bell/cup) on front cymbal
    cx_d, cy_d, rx_d, ry_d = 15.5, 14.9, 4.2, 3.4
    for y in range(10, 21):
        for x in range(10, 22):
            if not face_mask[y][x]:
                continue
            dx = (x - cx_d) / rx_d
            dy = (y - cy_d) / ry_d
            rd = math.hypot(dx, dy)
            if 1.0 < rd <= 1.24:
                # Base neck crease & cast self-shadow around raised dome
                if dx + dy > 0.35:
                    put(img, x, y, orange[0] if (dx + dy > 0.85) else orange[1])
                elif dx + dy < -0.35:
                    put(img, x, y, orange[2])
            elif rd <= 1.0:
                if rd > 0.86 and (dx + dy > 0.15):
                    put(img, x, y, orange[1])
                else:
                    # Spherical top-left lit dome shading
                    lx, ly = -0.38, -0.42
                    nz = math.sqrt(max(0.0, 1.0 - rd * rd))
                    dot = (-dx * -lx) + (-dy * -ly) + nz * 0.78
                    light = (dx * lx + dy * ly) * -1.1 + nz * 0.75
                    if light > 0.96:
                        col = yellow[5]
                    elif light > 0.84:
                        col = orange[5]
                    elif light > 0.66:
                        col = orange[4]
                    elif light > 0.44:
                        col = orange[3]
                    else:
                        col = orange[2]
                    put(img, x, y, col)

    # Center mounting hole & rim glint at dome apex
    put(img, 15, 15, orange[0])
    put(img, 16, 15, orange[1])
    put(img, 16, 16, orange[4])

    # 5. Low wooden cradle foreground cheeks & dipped front crossbar (3/4 view)
    # Left wooden cheek block (top plane y=20..21, front face y=22..26)
    rect(img, 3, 20, 7, 27, wood[0])
    hline(img, 4, 6, 20, wood[6])
    hline(img, 4, 6, 21, wood[5])
    put(img, 7, 21, wood[2])
    for yy in range(22, 27):
        put(img, 4, yy, wood[4])
        put(img, 5, yy, wood[3])
        put(img, 6, yy, wood[3] if yy < 25 else wood[2])
    put(img, 5, 24, wood[5])  # Joinery dowel pin

    # Right wooden cheek block (top plane y=20..21, front face y=22..26)
    rect(img, 24, 20, 28, 27, wood[0])
    hline(img, 25, 27, 20, wood[5])
    hline(img, 25, 27, 21, wood[4])
    put(img, 24, 21, wood[1])
    for yy in range(22, 27):
        put(img, 25, yy, wood[3])
        put(img, 26, yy, wood[2])
        put(img, 27, yy, wood[2] if yy < 24 else wood[1])
    put(img, 26, 24, wood[4])  # Joinery dowel pin

    # Dipped low front wooden stretcher rail cradling the bronze cymbal belly
    for x in range(7, 25):
        dip = 1 if (10 <= x <= 21) else 0
        y_top_out = 23 + dip
        y_top_plane = 24 + dip
        put(img, x, y_top_out, wood[0])
        if 13 <= x <= 18:
            # Contact shadow on wood rail top directly under cymbal rim
            put(img, x, y_top_plane, wood[2])
        elif x < 13:
            put(img, x, y_top_plane, wood[5])
        else:
            put(img, x, y_top_plane, wood[4])

        for yy in range(y_top_plane + 1, 27):
            grain = wood[4] if (yy == 25 and x in (8, 9, 11, 20)) else (
                wood[3] if x < 18 else wood[2]
            )
            put(img, x, yy, grain)
        put(img, x, 27, wood[0])

    return img


def draw_iron_tripod_lamp():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    kuro = RAMP["kuro"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]

    # 1. Floor contact shadows under the three tripod scroll feet & central hub
    # Back-right foot shadow
    hline(img, 21, 27, 38, pave[0])
    hline(img, 22, 26, 38, ink[0])
    hline(img, 22, 26, 39, pave[0])
    # Hub soft shadow
    hline(img, 13, 18, 40, pave[0])
    hline(img, 14, 17, 40, ink[0])
    # Left foot shadow
    hline(img, 4, 10, 42, pave[0])
    hline(img, 4, 10, 43, ink[0])
    hline(img, 5, 9, 44, pave[0])
    # Front-right-center foot shadow
    hline(img, 16, 22, 45, pave[0])
    hline(img, 16, 22, 46, ink[0])
    put(img, 15, 46, pave[0])
    put(img, 23, 45, pave[0])

    # 2. Black iron tripod curled feet & vertical stem via core-ribbon + 1px kuro[0] outline
    iron_core = {}

    def add_core(pts):
        for px, py, shade_idx in pts:
            if (px, py) not in iron_core or shade_idx > iron_core[(px, py)]:
                iron_core[(px, py)] = shade_idx

    # Back-right curled scroll foot (spreads right-back in 3/4 space)
    add_core([
        (17, 37, 2), (18, 37, 3), (19, 37, 3), (20, 38, 3),
        (21, 38, 3), (22, 38, 3), (23, 38, 2), (24, 38, 2),
        (25, 37, 2), (26, 36, 3), (26, 35, 4), (25, 34, 4),
        (24, 34, 3), (23, 35, 2),
    ])

    # Left curled scroll foot (spreads down-left with upward spiral volute)
    add_core([
        (14, 38, 3), (13, 38, 4), (12, 39, 4), (11, 39, 3),
        (10, 40, 4), (10, 41, 2), (9, 41, 4), (8, 42, 4),
        (7, 42, 3), (6, 42, 3), (5, 41, 4), (4, 40, 4),
        (4, 39, 5), (5, 38, 4), (6, 38, 3), (7, 39, 2),
    ])

    # Front curled scroll foot (spreads forward-down with right-curling volute)
    add_core([
        (15, 38, 4), (16, 38, 2), (15, 39, 4), (16, 39, 2),
        (16, 40, 4), (17, 40, 2), (16, 41, 4), (17, 41, 2),
        (16, 42, 4), (17, 43, 4), (17, 44, 4), (18, 45, 3),
        (19, 45, 3), (20, 45, 2), (21, 44, 3), (22, 43, 3),
        (21, 42, 4), (20, 41, 4), (19, 42, 2),
    ])

    # Central vertical wrought-iron stem (y=27..38) + two turned decorative collars
    for yy in range(27, 39):
        add_core([(15, yy, 4 if yy > 29 else 2), (16, yy, 2 if yy > 29 else 1)])

    for yc in (31, 35):
        add_core([
            (14, yc, 5), (15, yc, 4), (16, yc, 3), (17, yc, 1),
            (15, yc + 1, 3), (16, yc + 1, 1),
        ])

    # Render dilated kuro[0] material outline around all wrought-iron core pixels
    for (cx, cy) in list(iron_core.keys()):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1 and (cx + dx, cy + dy) not in iron_core:
                    put(img, cx + dx, cy + dy, kuro[0])
                elif abs(dx) == 1 and abs(dy) == 1:
                    # Keep outer corners crisp on curves
                    if (cx + dx, cy) in iron_core and (cx, cy + dy) in iron_core:
                        if (cx + dx, cy + dy) not in iron_core:
                            put(img, cx + dx, cy + dy, kuro[0])

    for (cx, cy), s_idx in iron_core.items():
        put(img, cx, cy, kuro[s_idx])

    # 3. Wrought-iron lamp gallery saucer/cup at top of stem (3/4 ellipse)
    dish_mask = [[False] * w for _ in range(h)]
    for y in range(24, 30):
        for x in range(8, 24):
            if ((x - 15.5) / 6.4) ** 2 + ((y - 26.3) / 1.9) ** 2 <= 1.0:
                dish_mask[y][x] = True

    for y in range(24, 30):
        for x in range(8, 24):
            if not dish_mask[y][x]:
                continue
            if is_boundary(dish_mask, x, y, w, h):
                put(img, x, y, kuro[0])
            else:
                if 14 <= x <= 17 and y == 27:
                    # Subtle warm amber bounce highlight on front iron lip
                    put(img, x, y, kuro[3])
                elif x < 13:
                    put(img, x, y, kuro[4])
                elif x < 17:
                    put(img, x, y, kuro[3])
                else:
                    put(img, x, y, kuro[1])

    # 4. Squat glowing amber glass lamp sitting beneath the copper shade
    lamp_mask = [[False] * w for _ in range(h)]
    cx_l, cy_l, rx_l, ry_l = 15.5, 21.8, 6.4, 4.6
    for y in range(15, 28):
        for x in range(8, 24):
            if ((x - cx_l) / rx_l) ** 2 + ((y - cy_l) / ry_l) ** 2 <= 1.0:
                lamp_mask[y][x] = True

    for y in range(15, 28):
        for x in range(8, 24):
            if not lamp_mask[y][x]:
                continue
            if is_boundary(lamp_mask, x, y, w, h):
                put(img, x, y, yellow[0] if x < 16 else orange[0])
            else:
                # Radial warm flame glow + moulded glass volume
                gx = (x - 15.0) / 5.4
                gy = (y - 21.6) / 3.9
                rg = math.hypot(gx, gy)
                if (x, y) in ((11, 20), (11, 21), (12, 20)):
                    col = yellow[5]  # Specular glass glint on left shoulder
                elif rg < 0.28:
                    col = yellow[5]
                elif rg < 0.50:
                    col = yellow[4]
                elif rg < 0.72:
                    col = yellow[3] if x in (13, 17) else orange[4]
                elif rg < 0.94:
                    col = orange[3] if x < 17 else yellow[2]
                else:
                    col = orange[2] if x < 18 else orange[1]
                put(img, x, y, col)

    # 5. Broad triangular copper shade in strict 3/4 top-down view
    # Built as exact union of homothetic cross-section ellipses from apex to broad base
    shade_mask = [[False] * w for _ in range(h)]
    shade_tmax = [[0.0] * w for _ in range(h)]
    steps = 80
    for s in range(steps + 1):
        t = s / float(steps)
        cy_t = 4.6 + 9.4 * t
        rx_t = 1.9 + 10.6 * t
        ry_t = 0.7 + 3.2 * t
        for y in range(3, 20):
            for x in range(2, 30):
                val = ((x - 15.5) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2
                if val <= 1.0:
                    shade_mask[y][x] = True
                    if t > shade_tmax[y][x]:
                        shade_tmax[y][x] = t

    # Cast warm overhang shadow onto the top 1px of the squat amber lamp right under shade rim
    for y in range(15, 21):
        for x in range(9, 23):
            if lamp_mask[y][x] and not shade_mask[y][x] and shade_mask[y - 1][x]:
                if not is_boundary(lamp_mask, x, y, w, h):
                    put(img, x, y, orange[1] if x >= 17 else orange[2])

    for y in range(3, 20):
        for x in range(2, 30):
            if not shade_mask[y][x]:
                continue
            if is_boundary(shade_mask, x, y, w, h):
                put(img, x, y, orange[0])
            else:
                t = max(0.05, shade_tmax[y][x])
                rx_t = 1.9 + 10.6 * t
                cos_th = max(-1.0, min(1.0, (x - 15.5) / rx_t))

                # Conical top-left metallic copper reflection
                if -0.66 <= cos_th <= -0.44:
                    idx = 5 if (-0.58 <= cos_th <= -0.50 and t < 0.86) else 4
                elif -0.82 <= cos_th < -0.66:
                    idx = 4
                elif cos_th < -0.82:
                    idx = 3
                elif -0.44 < cos_th <= 0.08:
                    idx = 3
                elif 0.08 < cos_th <= 0.56:
                    idx = 2
                else:
                    idx = 1

                # Rolled lower copper rim catch-light & small rivets
                if t > 0.89 and shade_mask[y + 1][x]:
                    idx = min(5, idx + 1)
                    if x in (7, 12, 19, 24):
                        idx = 1 if x >= 19 else 5

                put(img, x, y, orange[idx])

    # 6. Black iron finial collar & top cap ring at apex of shade
    cap_pts = [
        (14, 4, 4), (15, 4, 5), (16, 4, 3), (17, 4, 2),
        (15, 3, 5), (16, 3, 3),
        (14, 5, 3), (15, 5, 4), (16, 5, 2), (17, 5, 1),
    ]
    cap_set = {(px, py): s for px, py, s in cap_pts}
    for (px, py) in cap_set:
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx, ny) not in cap_set and ny <= 5:
                put(img, nx, ny, kuro[0])
    put(img, 15, 6, kuro[0])
    put(img, 16, 6, kuro[0])
    for (px, py), s in cap_set.items():
        put(img, px, py, kuro[s])

    return img


def draw_giants_brass_zipper():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    kawara = RAMP["kawara"]
    yellow = RAMP["yellow"]
    orange = RAMP["orange"]

    def band_offset(x):
        if x >= 20:
            return 0
        t = (20.0 - x) / 18.0
        return int(round(5.0 * (t ** 1.12)))

    # 1. Closed right half (x = 28..45): fabric tapes, interlocked giant teeth, bottom-stop
    # Floor contact shadow under closed right half
    hline(img, 28, 45, 24, ink[0])
    put(img, 45, 23, pave[0])
    hline(img, 30, 44, 25, pave[0])

    # Upper & lower closed heavy canvas tapes (kawara ramp)
    for x in range(27, 45):
        # Upper tape (y = 7..11)
        put(img, x, 7, kawara[0])
        put(img, x, 8, kawara[3] if (x % 2 == 0) else kawara[2])
        put(img, x, 9, kawara[3])
        put(img, x, 10, kawara[2] if (x % 2 == 0) else kawara[3])
        put(img, x, 11, kawara[4])  # Raised corded bead

        # Lower tape (y = 18..23): top plane + 3/4 front vertical thickness wall
        put(img, x, 18, kawara[4])  # Raised corded bead
        put(img, x, 19, kawara[3])
        put(img, x, 20, kawara[3] if (x % 2 == 1) else kawara[2])
        put(img, x, 21, kawara[2])
        put(img, x, 22, kawara[1])  # Front thickness edge
        put(img, x, 23, kawara[0])  # Bottom outline

    vline(img, 44, 7, 23, kawara[0])

    # Interlocked giant brass teeth track (x = 28..42, y = 11..18)
    for x in range(28, 43):
        phase = (x - 28) % 4
        # phase 0,1 = upper tooth; phase 2,3 = lower tooth interlocking
        if phase in (0, 1):
            is_left = (phase == 0)
            put(img, x, 10, yellow[0])
            put(img, x, 11, yellow[4] if is_left else yellow[3])
            put(img, x, 12, yellow[5] if is_left else yellow[3])
            put(img, x, 13, yellow[4] if is_left else yellow[3])
            put(img, x, 14, yellow[3] if is_left else yellow[2])
            put(img, x, 15, yellow[2] if is_left else yellow[1])
            put(img, x, 16, yellow[1])  # Tooth front thickness
            put(img, x, 17, yellow[0])  # Tooth bottom outline over lower bead
        else:
            is_left = (phase == 2)
            put(img, x, 11, kawara[1])
            put(img, x, 12, yellow[0])  # Upper outline of lower tooth tip
            put(img, x, 13, yellow[5] if is_left else yellow[3])
            put(img, x, 14, yellow[4] if is_left else yellow[3])
            put(img, x, 15, yellow[3] if is_left else yellow[2])
            put(img, x, 16, yellow[3] if is_left else yellow[2])
            put(img, x, 17, yellow[2] if is_left else yellow[1])
            put(img, x, 18, yellow[1])
            put(img, x, 19, yellow[0])

    # Chunky brass bottom-stop clasp at right end (x = 43..45, y = 10..19)
    rect(img, 42, 10, 45, 19, yellow[0])
    for yy in range(11, 17):
        put(img, 43, yy, yellow[4] if yy < 13 else yellow[3])
        put(img, 44, yy, yellow[3] if yy < 13 else yellow[2])
    hline(img, 43, 44, 17, yellow[1])
    hline(img, 43, 44, 18, orange[1])

    # 2. Left half (x = 2..20): two spreading toothed bands forming an open V behind slider
    # Upper spreading fabric tape
    for x in range(2, 21):
        off = band_offset(x)
        yt = 7 - off
        put(img, x, yt, kawara[0])
        if x == 2:
            vline(img, 2, yt, yt + 6, kawara[0])
            put(img, 2, yt + 7, ink[0])
        else:
            put(img, x, yt + 1, kawara[3] if (x % 2 == 0) else kawara[2])
            put(img, x, yt + 2, kawara[3])
            put(img, x, yt + 3, kawara[2] if (x % 2 == 1) else kawara[3])
            put(img, x, yt + 4, kawara[4])  # Corded inner bead
            put(img, x, yt + 5, kawara[1])  # Front thickness of upper tape
            put(img, x, yt + 6, kawara[0])  # Bottom outline of upper tape
            put(img, x, yt + 7, ink[0])     # Contact shadow onto floor in open V-gap

    # Upper spreading individual giant brass teeth protruding downward into V-gap
    # End-stop clip at x=3..4 plus open teeth at x=6..7, 10..11, 14..15, 18..19
    upper_teeth = [(3, True), (6, False), (10, False), (14, False), (18, False)]
    for xt, is_stop in upper_teeth:
        off = band_offset(xt)
        yb = 11 - off  # Bead y
        y_start = yb - (2 if is_stop else 1)
        y_end = yb + 4
        # Tooth outline
        for yy in range(y_start, y_end + 1):
            put(img, xt - 1, yy, yellow[0])
            put(img, xt + 2, yy, yellow[0])
        hline(img, xt, xt + 1, y_start, yellow[0])
        hline(img, xt, xt + 1, y_end, yellow[0])
        # Floor contact shadow below protruding upper tooth
        hline(img, xt, xt + 1, y_end + 1, ink[0])
        # Tooth 3D top surface & front thickness face
        for yy in range(y_start + 1, y_end - 1):
            put(img, xt, yy, yellow[5] if yy == y_start + 1 else yellow[4])
            put(img, xt + 1, yy, yellow[3] if yy <= y_start + 2 else yellow[2])
        put(img, xt, y_end - 1, yellow[1])
        put(img, xt + 1, y_end - 1, orange[1])

    # Lower spreading fabric tape (x = 2..20)
    for x in range(2, 21):
        off = band_offset(x)
        yb = 18 + off  # Corded inner bead y
        if x == 2:
            vline(img, 2, yb - 1, yb + 5, kawara[0])
            put(img, 2, yb + 6, pave[0])
        else:
            put(img, x, yb - 1, kawara[0])
            put(img, x, yb, kawara[4])      # Raised corded bead
            put(img, x, yb + 1, kawara[3])
            put(img, x, yb + 2, kawara[3] if (x % 2 == 0) else kawara[2])
            put(img, x, yb + 3, kawara[2])
            put(img, x, yb + 4, kawara[1])  # Front vertical thickness wall
            put(img, x, yb + 5, kawara[0])  # Bottom outline
            put(img, x, yb + 6, ink[0])     # Floor contact shadow
            if x in (4, 5, 6, 7, 8, 9, 10, 11, 12):
                put(img, x, yb + 7, pave[0])

    # Lower spreading individual giant brass teeth protruding upward into V-gap
    # Offset by half-pitch from upper teeth: end-stop x=3..4, teeth x=8..9, 12..13, 16..17
    lower_teeth = [(3, True), (8, False), (12, False), (16, False)]
    for xt, is_stop in lower_teeth:
        off = band_offset(xt)
        yb = 18 + off
        y_start = yb - 4
        y_end = yb + (2 if is_stop else 1)
        for yy in range(y_start, y_end + 1):
            put(img, xt - 1, yy, yellow[0])
            put(img, xt + 2, yy, yellow[0])
        hline(img, xt, xt + 1, y_start, yellow[0])
        hline(img, xt, xt + 1, y_end, yellow[0])
        for yy in range(y_start + 1, y_end - 1):
            put(img, xt, yy, yellow[5] if yy == y_start + 1 else yellow[4])
            put(img, xt + 1, yy, yellow[3] if yy <= y_start + 2 else yellow[2])
        put(img, xt, y_end - 1, yellow[1])
        put(img, xt + 1, y_end - 1, orange[1])

    # 3. Chunky cast-brass Y-slider (x = 18..29, y = 7..23)
    # Contact shadow under slider front face
    hline(img, 19, 28, 23, ink[0])
    hline(img, 20, 27, 24, pave[0])

    slider_top = [[False] * w for _ in range(h)]
    slider_full = [[False] * w for _ in range(h)]
    for x in range(18, 30):
        if x == 18:
            # Y-channel dual entry lobes on left face of slider with center splitter
            y1, y2_top, y2_bot = 8, 17, 21
            for y in range(y1, y2_bot + 1):
                if y in (13, 14):
                    continue
                slider_full[y][x] = True
                if y <= y2_top:
                    slider_top[y][x] = True
        elif 19 <= x <= 23:
            for y in range(7, 23):
                slider_full[y][x] = True
                if y <= 18:
                    slider_top[y][x] = True
        elif 24 <= x <= 28:
            y_hi = 8 if x >= 27 else 7
            y_top_end = 17
            y_bot_end = 21 if x >= 27 else 22
            for y in range(y_hi, y_bot_end + 1):
                slider_full[y][x] = True
                if y <= y_top_end:
                    slider_top[y][x] = True
        elif x == 29:
            for y in range(9, 21):
                slider_full[y][x] = True
                if y <= 16:
                    slider_top[y][x] = True

    for y in range(6, 25):
        for x in range(17, 31):
            if not slider_full[y][x]:
                continue
            if is_boundary(slider_full, x, y, w, h):
                put(img, x, y, yellow[0])
            elif slider_top[y][x]:
                # Top plane of chunky slider with crisp bevels
                if not slider_top[y + 1][x]:
                    # Front bevel ridge separating top plane from front vertical wall
                    put(img, x, y, yellow[4] if x < 26 else yellow[3])
                elif y <= 9 or (x <= 20 and y <= 12):
                    put(img, x, y, yellow[5] if (x <= 21 and y == 8) else yellow[4])
                elif x >= 27 or y >= 16:
                    put(img, x, y, yellow[2])
                else:
                    put(img, x, y, yellow[3])
            else:
                # 4px front vertical face of chunky slider
                if slider_top[y - 1][x]:
                    put(img, x, y, orange[2] if x >= 24 else yellow[2])
                else:
                    put(img, x, y, orange[1] if x >= 25 else yellow[1])

    # Center Y-splitter dark channel groove on left mouth
    put(img, 19, 13, orange[1])
    put(img, 19, 14, yellow[0])

    # Raised central slider bridge/arch holding the pull tab (x = 22..26, y = 10..15)
    rect(img, 22, 10, 26, 15, yellow[0])
    hline(img, 23, 25, 11, yellow[5])
    hline(img, 23, 25, 12, yellow[4])
    hline(img, 23, 25, 13, yellow[3])
    hline(img, 23, 25, 14, orange[1])

    # 4. Broad oval brass pull tab (x = 24..40, y = 12..28) angled slightly forward-right
    # Uses CSG plate extrusion (top surface minus oval cutout, extruded +2px in +y)
    ang = 0.34
    ca, sa = math.cos(ang), math.sin(ang)

    def in_rot_ellipse(px, py, ecx, ecy, ea, eb):
        dx = px - ecx
        dy = py - ecy
        rx = dx * ca + dy * sa
        ry = -dx * sa + dy * ca
        return (rx / ea) ** 2 + (ry / eb) ** 2 <= 1.0

    plate = [[False] * w for _ in range(h)]
    hole = [[False] * w for _ in range(h)]
    for y in range(11, 29):
        for x in range(23, 42):
            outer = in_rot_ellipse(x, y, 32.8, 19.6, 7.2, 4.5)
            # Hinge neck looping into the slider bridge
            neck = in_rot_ellipse(x, y, 26.2, 15.2, 2.5, 1.8)
            is_hole = in_rot_ellipse(x, y, 33.8, 20.0, 3.3, 2.1)
            if is_hole:
                hole[y][x] = True
            if (outer or neck) and not is_hole:
                plate[y][x] = True

    tab_full = [[False] * w for _ in range(h)]
    for y in range(11, 30):
        for x in range(23, 42):
            if plate[y][x] or (y >= 1 and plate[y - 1][x]) or (y >= 2 and plate[y - 2][x]):
                tab_full[y][x] = True

    # Contact shadow on floor / tape underneath the broad oval pull tab & inside hole
    for y in range(12, 30):
        for x in range(24, 42):
            if tab_full[y - 1][x] and not tab_full[y][x]:
                put(img, x, y, ink[0])
                if y + 1 < h and not tab_full[y + 1][x] and x >= 28:
                    put(img, x, y + 1, pave[0])
            elif hole[y][x] and not tab_full[y][x]:
                # Dark occluded recess visible right through the oval pull-tab hole
                put(img, x, y, ink[0] if y <= 21 else kawara[0])

    for y in range(11, 30):
        for x in range(23, 42):
            if not tab_full[y][x]:
                continue
            if is_boundary(tab_full, x, y, w, h):
                put(img, x, y, yellow[0])
            elif plate[y][x]:
                # Top surface of the broad oval pull tab
                if is_boundary(plate, x, y, w, h) and not plate[y + 1][x]:
                    # Crisp rim bevel along front edge & around hole
                    put(img, x, y, yellow[4] if x < 36 else yellow[3])
                elif is_boundary(plate, x, y, w, h) and hole[y - 1][x]:
                    # Bright inner catchlight on lower lip of oval cutout hole
                    put(img, x, y, yellow[5] if x < 35 else yellow[4])
                else:
                    dx = (x - 32.8) / 7.2
                    dy = (y - 19.6) / 4.5
                    lit = -(dx * 0.55 + dy * 0.80)
                    if lit > 0.42:
                        col = yellow[5]
                    elif lit > 0.14:
                        col = yellow[4]
                    elif lit > -0.25:
                        col = yellow[3]
                    else:
                        col = yellow[2]
                    put(img, x, y, col)
            else:
                # Extruded 2px front brass thickness wall (outer rim & inner hole wall)
                put(img, x, y, yellow[1] if plate[y - 1][x] else orange[1])

    # Hinge clasp dark crease where pull-tab loop threads into slider bridge
    put(img, 25, 13, yellow[0])
    put(img, 25, 14, yellow[4])
    put(img, 26, 14, yellow[5])
    put(img, 24, 15, orange[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-cymbal-pair", (32, 32), draw_copper_cymbal_pair()),
        ("fa-iron-tripod-lamp", (32, 48), draw_iron_tripod_lamp()),
        ("fa-giants-brass-zipper", (48, 32), draw_giants_brass_zipper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()