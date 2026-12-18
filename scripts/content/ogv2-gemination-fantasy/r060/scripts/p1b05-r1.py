import math
import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_a(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


def in_ellipse(px, py, cx, cy, rx, ry):
    if rx <= 0 or ry <= 0:
        return False
    dx = (px - cx) / rx
    dy = (py - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_contact_shadow(img, cx, cy, rx, ry):
    c_inner = PAL["kuro"][0]
    c_outer = PAL["asphalt"][0]
    for y in range(32):
        for x in range(32):
            px, py = x + 0.5, y + 0.5
            if in_ellipse(px, py, cx, cy, rx, ry):
                if in_ellipse(px, py, cx - 0.3, cy - 0.3, rx * 0.82, ry * 0.80):
                    put(img, x, y, c_inner)
                else:
                    put(img, x, y, c_outer)


def make_giants_lantern_cap():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    steel = PAL["steel"]
    copper = PAL["orange"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the broad iron rim
    draw_contact_shadow(img, 16.2, 24.8, 13.6, 5.8)

    # 2. Broad iron base rim resting broad rim down in 3/4 top-down view
    rim_cx, rim_top_cy, rim_bot_cy = 16.0, 22.0, 24.2
    rim_rx, rim_ry = 13.5, 5.6

    skirt_mask = set()
    for y in range(32):
        for x in range(32):
            px, py = x + 0.5, y + 0.5
            in_bot = in_ellipse(px, py, rim_cx, rim_bot_cy, rim_rx, rim_ry)
            in_top = in_ellipse(px, py, rim_cx, rim_top_cy, rim_rx, rim_ry)
            if in_bot or in_top or (
                abs(px - rim_cx) <= rim_rx and rim_top_cy <= py <= rim_bot_cy
            ):
                if abs(px - rim_cx) <= rim_rx:
                    dx_n = (px - rim_cx) / rim_rx
                    y_min = rim_top_cy - rim_ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
                    y_max = rim_bot_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
                    if y_min <= py <= y_max:
                        skirt_mask.add((x, y))

    for (x, y) in skirt_mask:
        px = x + 0.5
        if px < 8:
            col = steel[2]
        elif px < 15:
            col = steel[3]
        elif px < 22:
            col = steel[2]
        else:
            col = steel[1]
        put(img, x, y, col)

    # Top flat flange plane of the broad iron rim
    flange_mask = set()
    for y in range(32):
        for x in range(32):
            px, py = x + 0.5, y + 0.5
            if in_ellipse(px, py, rim_cx, rim_top_cy, rim_rx, rim_ry):
                flange_mask.add((x, y))
                light = -0.55 * ((px - rim_cx) / rim_rx) - 0.45 * ((py - rim_top_cy) / rim_ry)
                if light > 0.30:
                    col = steel[5]
                elif light > 0.05:
                    col = steel[4]
                elif light > -0.22:
                    col = steel[3]
                else:
                    col = steel[2]
                put(img, x, y, col)

    # Crisp bevel highlight along front lip of top flange, dark steel[0] on outer silhouette
    for (x, y) in skirt_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in skirt_mask:
                put(img, x, y, steel[0])
                break

    for (x, y) in flange_mask:
        if (x, y + 1) not in flange_mask and (x, y + 1) in skirt_mask:
            if 5 <= x <= 14:
                put(img, x, y, steel[6])
            elif 15 <= x <= 21:
                put(img, x, y, steel[4])
            elif 22 <= x <= 27:
                put(img, x, y, steel[3])

    # Flange iron rivets
    for rx_p, ry_p in ((5, 22), (9, 25), (16, 26), (22, 25), (26, 22)):
        if (rx_p, ry_p) in flange_mask:
            put(img, rx_p, ry_p, steel[6] if rx_p < 20 else steel[4])
            if (rx_p + 1, ry_p) in flange_mask:
                put(img, rx_p + 1, ry_p, steel[1])

    # 3. Low copper dome nested inside the broad iron rim
    dome_mask = {}
    for step in range(45):
        h = step / 44.0
        cy_h = 21.4 - h * 7.8
        rx_h = 10.2 * math.sqrt(max(0.0, 1.0 - 0.72 * h * h))
        ry_h = rx_h * 0.41
        for y in range(10, 27):
            for x in range(4, 28):
                px, py = x + 0.5, y + 0.5
                if in_ellipse(px, py, 16.0, cy_h, rx_h, ry_h):
                    if (x, y) not in dome_mask or h > dome_mask[(x, y)]:
                        dome_mask[(x, y)] = h

    for (x, y), h in dome_mask.items():
        px, py = x + 0.5, y + 0.5
        nx = (px - 16.0) / 10.2
        ny = (py - (21.4 - h * 7.8)) / 4.3
        nz = 0.35 + 0.65 * h
        n_len = math.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx / n_len, ny / n_len, nz / n_len
        dot = nx * (-0.58) + ny * (-0.42) + nz * 0.70

        if dot > 0.76:
            col = copper[5]
        elif dot > 0.52:
            col = copper[4]
        elif dot > 0.22:
            col = copper[3]
        elif dot > -0.08:
            col = copper[2]
        else:
            col = copper[1]

        if x in (12, 19) and 14 <= y <= 18 and col != copper[5]:
            idx = max(1, copper.index(col) - 1)
            col = copper[idx]

        put(img, x, y, col)

    # Copper dome material outline
    for (x, y) in list(dome_mask.keys()):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in dome_mask:
                put(img, x, y, copper[0])
                break

    # 4. Three dark front vents on the front slope of the low copper dome
    vents = [
        (9, 19, True),
        (15, 20, True),
        (21, 19, False),
    ]
    for vx, vy, is_lit in vents:
        brow_hi = copper[5] if is_lit else copper[4]
        brow_mid = copper[4] if is_lit else copper[3]
        put(img, vx - 1, vy - 1, copper[2] if is_lit else copper[1])
        put(img, vx, vy - 2, brow_hi)
        put(img, vx + 1, vy - 2, brow_mid)
        put(img, vx + 2, vy - 1, copper[1])

        for fx in range(vx - 1, vx + 3):
            for fy in range(vy - 1, vy + 2):
                if (fx, fy) in dome_mask:
                    put(img, fx, fy, copper[0])
        put(img, vx, vy - 1, brow_hi)
        put(img, vx + 1, vy - 1, brow_mid)

        # Deep dark interior vent slot
        put(img, vx, vy, ink[0])
        put(img, vx + 1, vy, ink[0])
        put(img, vx, vy + 1, ink[0])
        put(img, vx + 1, vy + 1, copper[0] if not is_lit else ink[0])

        if (vx, vy + 2) in dome_mask:
            put(img, vx, vy + 2, copper[3] if is_lit else copper[2])
        if (vx + 1, vy + 2) in dome_mask:
            put(img, vx + 1, vy + 2, copper[2] if is_lit else copper[1])

    # 5. Iron crown collar atop the copper dome
    collar_bot = set()
    collar_top = set()
    for y in range(9, 17):
        for x in range(9, 23):
            px, py = x + 0.5, y + 0.5
            if in_ellipse(px, py, 16.0, 13.3, 5.2, 2.2) or (
                abs(px - 16.0) <= 5.0 and 12.0 <= py <= 13.3
            ):
                collar_bot.add((x, y))
            if in_ellipse(px, py, 16.0, 12.0, 5.0, 2.0):
                collar_top.add((x, y))

    collar_all = collar_bot | collar_top
    for (x, y) in collar_all:
        if (x, y) in collar_top:
            col = steel[5] if x < 14 else (steel[4] if x < 18 else steel[3])
        else:
            col = steel[3] if x < 15 else (steel[2] if x < 19 else steel[1])
        put(img, x, y, col)

    for (x, y) in collar_all:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in collar_all:
                put(img, x, y, steel[0])
                break

    # 6. Large square iron carry loop rising above the dome + side bracket lugs
    draw.rectangle([7, 10, 10, 13], fill=steel[3], outline=steel[0])
    put(img, 8, 11, steel[5])
    draw.rectangle([21, 10, 24, 13], fill=steel[2], outline=steel[0])
    put(img, 22, 11, steel[4])

    loop_pixels = set()
    for y in range(1, 12):
        for x in range(8, 24):
            if 12 <= x <= 19 and 5 <= y <= 10:
                continue
            loop_pixels.add((x, y))

    for (x, y) in loop_pixels:
        if y == 2:
            col = steel[6] if x < 14 else (steel[5] if x < 19 else steel[4])
        elif y == 3:
            col = steel[4] if x < 15 else (steel[3] if x < 20 else steel[2])
        elif x <= 11:
            col = steel[5] if x == 9 else steel[3]
        else:
            col = steel[4] if x == 21 else steel[2]
        put(img, x, y, col)

    for (x, y) in loop_pixels:
        if y == 11 and x in (9, 10, 21, 22):
            continue
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in loop_pixels and not (ny >= 11 and (nx, ny) in collar_all):
                put(img, x, y, steel[0])
                break

    put(img, 9, 2, steel[6])
    put(img, 10, 2, steel[6])
    put(img, 9, 11, steel[6])
    put(img, 22, 11, steel[5])

    return img


def make_limestone_cask_husk():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    white = PAL["white"]
    concrete = PAL["concrete"]

    # 1. Soft contact shadow under upright barrel base
    draw_contact_shadow(img, 16.3, 26.5, 11.2, 4.2)

    cx = 16.0
    y_top_c = 6.8
    y_bot_c = 25.4

    def barrel_rx(t):
        return 9.4 + 2.2 * math.sin(math.pi * max(0.0, min(1.0, t)))

    def barrel_ry(t):
        return 3.6 + 0.6 * math.sin(math.pi * max(0.0, min(1.0, t)))

    def barrel_yc(t):
        return y_top_c + t * (y_bot_c - y_top_c)

    jagged_top_t = [
        -0.05,
        0.03,
        -0.02,
        0.99,
        0.99,
        -0.04,
        0.04,
        -0.06,
        0.02,
        -0.08,
        0.04,
        -0.06,
        0.03,
        -0.09,
        0.02,
        -0.04,
    ]

    wedge_a0 = 0.30 * math.pi
    wedge_a1 = 0.66 * math.pi

    # 2. Back staves, jagged top brown lip, and deep dark hollow
    back_wood_pixels = {}
    hollow_pixels = set()

    for ti in range(-12, 105):
        t = ti / 100.0
        yc = barrel_yc(t)
        rx_o = barrel_rx(t)
        ry_o = barrel_ry(t)
        rx_i = rx_o - 1.7
        ry_i = ry_o - 0.9

        for ai in range(180, 361):
            theta = math.radians(ai)
            stave_idx = min(15, 8 + int(((ai - 180) / 180.0) * 8))
            t_top = jagged_top_t[stave_idx]
            if t < t_top:
                continue

            for rad_step in (0.0, 0.5, 1.0):
                rx = rx_i + rad_step * (rx_o - rx_i)
                ry = ry_i + rad_step * (ry_o - ry_i)
                px = int(cx + rx * math.cos(theta))
                py = int(yc + ry * math.sin(theta))
                if not (0 <= px < 32 and 0 <= py < 32):
                    continue

                if t <= t_top + 0.09:
                    is_seam = ((ai - 180) % 22) <= 2
                    if is_seam:
                        col = wood[2]
                    elif ai < 265:
                        col = cedar[5] if rad_step < 0.8 else wood[5]
                    else:
                        col = cedar[4] if rad_step < 0.8 else wood[4]
                    back_wood_pixels[(px, py)] = col
                elif rad_step == 1.0 and (ai < 196 or ai > 344):
                    back_wood_pixels[(px, py)] = wood[4] if ai < 196 else wood[2]
                else:
                    hollow_pixels.add((px, py))

    for y in range(4, 28):
        for x in range(6, 26):
            px, py = x + 0.5, y + 0.5
            t_est = max(0.0, min(1.0, (py - y_top_c) / (y_bot_c - y_top_c)))
            rx_i = barrel_rx(t_est) - 1.5
            ry_i = barrel_ry(t_est) - 0.8
            if abs(px - cx) <= rx_i:
                dx_n = (px - cx) / rx_i
                y_back_lip = y_top_c - ry_i * math.sqrt(max(0.0, 1.0 - dx_n * dx_n)) + 1.2
                y_floor = y_bot_c + ry_i * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
                if y_back_lip <= py <= y_floor:
                    hollow_pixels.add((x, y))

    for (x, y), col in back_wood_pixels.items():
        put(img, x, y, col)

    for (x, y) in list(back_wood_pixels.keys()):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in back_wood_pixels and (nx, ny) not in hollow_pixels:
                put(img, x, y, wood[0])
                break

    for (x, y) in hollow_pixels:
        if (x, y) in back_wood_pixels:
            continue
        if y <= 7 and x in (11, 15, 19):
            put(img, x, y, darkwood[1])
        elif (x + y) % 5 == 0 and x > 18 and y < 11:
            put(img, x, y, ink[0])
        else:
            put(img, x, y, darkwood[0])

    for (x, y) in list(back_wood_pixels.keys()):
        if (x, y + 1) in hollow_pixels and (x, y + 1) not in back_wood_pixels:
            put(img, x, y + 1, wood[0])

    # 3. Intact front staves with missing broad wedge in front and broken bottom stumps
    front_stave_pixels = {}
    right_cut_wall = set()

    for ti in range(-10, 102):
        t = ti / 100.0
        yc = barrel_yc(t)
        rx_o = barrel_rx(t)
        ry_o = barrel_ry(t)

        for ai in range(0, 181):
            theta = math.radians(ai)
            if wedge_a0 <= theta <= wedge_a1:
                sub = int(((theta - wedge_a0) / (wedge_a1 - wedge_a0)) * 5)
                stump_starts = [0.89, 0.96, 0.91, 0.97, 0.90]
                t_start = stump_starts[min(4, sub)]
                if t < t_start:
                    continue
                is_stump_tip = t <= t_start + 0.05
            else:
                if theta < wedge_a0:
                    stave_idx = 0 if ai < 27 else 1
                else:
                    stave_idx = 5 if ai < 140 else (6 if ai < 162 else 7)
                t_top = jagged_top_t[stave_idx]
                if t < t_top:
                    continue
                is_stump_tip = t <= t_top + 0.06

            px = int(cx + rx_o * math.cos(theta))
            py = int(yc + ry_o * math.sin(theta))
            if not (0 <= px < 32 and 0 <= py < 32):
                continue

            is_seam = ai in (26, 27, 139, 140, 161, 162)
            if is_stump_tip:
                col = cedar[5] if ai > 90 else cedar[4]
            elif is_seam:
                col = wood[1]
            else:
                if ai >= 145:
                    col = wood[5]
                elif ai >= 115:
                    col = wood[6] if (py % 4 != 0) else cedar[4]
                elif ai >= 60:
                    col = wood[4]
                elif ai >= 32:
                    col = wood[3] if (py % 5 != 0) else wood[4]
                elif ai >= 14:
                    col = wood[2]
                else:
                    col = wood[1]
            front_stave_pixels[(px, py)] = col

        if t >= jagged_top_t[1]:
            for r_frac in (0.86, 0.93):
                px_cut = int(cx + (rx_o * r_frac) * math.cos(wedge_a0))
                py_cut = int(yc + (ry_o * r_frac) * math.sin(wedge_a0))
                if (px_cut, py_cut) not in front_stave_pixels:
                    right_cut_wall.add((px_cut, py_cut))

    for (x, y) in right_cut_wall:
        put(img, x, y, cedar[3] if y < 18 else wood[4])

    for (x, y), col in front_stave_pixels.items():
        put(img, x, y, col)

    all_front_wood = set(front_stave_pixels.keys()) | right_cut_wall
    for (x, y) in all_front_wood:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_front_wood and (nx, ny) not in back_wood_pixels:
                if ny == y - 1 and front_stave_pixels.get((x, y)) in (cedar[4], cedar[5]) and y < 12:
                    put(img, x, y - 1, wood[0])
                else:
                    put(img, x, y, wood[0])
                    break

    for (x, y), col in back_wood_pixels.items():
        if col in (cedar[4], cedar[5]) and get_a(img, x, y - 1) == 255:
            put(img, x, y, col)
    for (x, y), col in front_stave_pixels.items():
        if col in (cedar[4], cedar[5]) and y < 12 and get_a(img, x, y - 1) == 255:
            put(img, x, y, col)

    # 4. Two white limestone bands wrapped around the staves and bridging across the empty hollow
    for t_band in (0.31, 0.70):
        yc_b = barrel_yc(t_band)
        rx_b = barrel_rx(t_band) + 0.85
        ry_b = barrel_ry(t_band) + 0.35

        band_rows = {}
        for xi in range(3, 29):
            px = xi + 0.5
            if abs(px - cx) <= rx_b:
                dx_n = (px - cx) / rx_b
                y_arc = yc_b + ry_b * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
                band_rows[xi] = int(round(y_arc)) - 2

        min_bx = min(band_rows)
        max_bx = max(band_rows)
        for bx, by_top in band_rows.items():
            for dy in range(4):
                by = by_top + dy
                if dy == 0 or dy == 3 or bx == min_bx or bx == max_bx:
                    if dy == 0 and 11 <= bx <= 20:
                        put(img, bx, by, white[1] if bx > 17 else white[2])
                    else:
                        put(img, bx, by, concrete[0])
                elif dy == 1:
                    if bx < 8:
                        col = white[4]
                    elif bx < 17:
                        col = white[6]
                    elif bx < 23:
                        col = white[5]
                    else:
                        col = white[3]
                    if bx in (13, 20):
                        col = white[3]
                    put(img, bx, by, col)
                else:
                    if bx < 8:
                        col = white[3]
                    elif bx < 17:
                        col = white[5]
                    elif bx < 23:
                        col = white[3]
                    else:
                        col = white[1]
                    if bx in (9, 18):
                        col = white[2]
                    put(img, bx, by, col)

    return img


def draw_thick_arrowhead(img, face_poly, thickness_offset, dowel_pt):
    red = PAL["red"]
    cedar = PAL["cedar"]
    ox, oy = thickness_offset

    back_poly = [(vx + ox, vy + oy) for (vx, vy) in face_poly]
    back_mask = set()
    face_mask = set()

    for y in range(32):
        for x in range(32):
            px, py = x + 0.5, y + 0.5
            if point_in_poly(px, py, back_poly):
                back_mask.add((x, y))
            if point_in_poly(px, py, face_poly):
                face_mask.add((x, y))

    combined = back_mask | face_mask

    xs = [p[0] for p in face_mask] or [16]
    ys = [p[1] for p in face_mask] or [8]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(1.0, float(max_x - min_x))
    span_y = max(1.0, float(max_y - min_y))

    for (x, y) in back_mask:
        put(img, x, y, red[1])

    for (x, y) in face_mask:
        u = (x - min_x) / span_x
        v = (y - min_y) / span_y
        light = 1.0 - (0.55 * u + 0.45 * v)
        if light > 0.72:
            col = red[5]
        elif light > 0.48:
            col = red[4]
        elif light > 0.24:
            col = red[3]
        else:
            col = red[2]

        if (x + 2 * y) % 7 == 0 and col in (red[3], red[4]):
            col = red[red.index(col) - 1]
        put(img, x, y, col)

    for (x, y) in face_mask:
        if (x + ox, y + oy) in back_mask and (x + ox, y + oy) not in face_mask:
            if get_a(img, x, y) == 255:
                put(img, x, y, red[2])

    for (x, y) in combined:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in combined:
                put(img, x, y, red[0])
                break

    for (x, y) in face_mask:
        is_border = any((nx, ny) not in combined for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if not is_border:
            top_left_near = ((x - 1, y) not in face_mask or (x, y - 1) not in face_mask)
            if top_left_near and (x - min_x) / span_x + (y - min_y) / span_y < 0.95:
                put(img, x, y, red[5])

    dx_p, dy_p = dowel_pt
    if (dx_p, dy_p) in face_mask:
        put(img, dx_p, dy_p, cedar[5])


def make_cave_guideposts_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]

    # 1. Soft contact shadow under the squat back basket
    draw_contact_shadow(img, 16.0, 27.3, 10.6, 3.6)

    # 2. Squat back basket geometry with side strap loops
    basket_cx = 16.0
    rim_cy, rim_rx, rim_ry = 16.8, 10.5, 3.3
    base_cy, base_rx, base_ry = 26.6, 8.8, 2.4

    for sy in range(19, 25):
        put(img, 4, sy, wood[0])
        put(img, 5, sy, wood[3] if sy < 22 else wood[2])
        put(img, 27, sy, wood[0])
        put(img, 26, sy, wood[2] if sy < 22 else wood[1])
    put(img, 4, 18, wood[0])
    put(img, 5, 18, wood[0])
    put(img, 4, 25, wood[0])
    put(img, 5, 25, wood[0])
    put(img, 26, 18, wood[0])
    put(img, 27, 18, wood[0])
    put(img, 26, 25, wood[0])
    put(img, 27, 25, wood[0])

    # Back braided rim and dark hollow interior cavity of the basket
    for y in range(13, 29):
        for x in range(5, 27):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, (py - rim_cy) / (base_cy - rim_cy)))
            cur_rx = rim_rx + t * (base_rx - rim_rx) + 0.4 * math.sin(math.pi * t)
            cur_ry = rim_ry + t * (base_ry - rim_ry)

            in_top_rim = in_ellipse(px, py, basket_cx, rim_cy, rim_rx, rim_ry)
            in_body = abs(px - basket_cx) <= cur_rx and (
                rim_cy <= py <= base_cy + cur_ry * math.sqrt(max(0.0, 1.0 - ((px - basket_cx) / cur_rx) ** 2))
            )
            if in_top_rim or in_body:
                put(img, x, y, darkwood[0])

    back_rim_mask = set()
    for y in range(13, 18):
        for x in range(5, 27):
            px, py = x + 0.5, y + 0.5
            if in_ellipse(px, py, basket_cx, rim_cy, rim_rx, rim_ry) and not in_ellipse(
                px, py, basket_cx, rim_cy + 0.2, rim_rx - 2.0, rim_ry - 1.2
            ):
                back_rim_mask.add((x, y))
                braid = (x + y) % 3
                if x < 14:
                    col = straw[4] if braid == 0 else (straw[3] if braid == 1 else straw[2])
                else:
                    col = straw[3] if braid == 0 else (straw[2] if braid == 1 else straw[1])
                put(img, x, y, col)

    for (x, y) in back_rim_mask:
        if not in_ellipse(x + 0.5, y - 0.5, basket_cx, rim_cy, rim_rx, rim_ry):
            put(img, x, y, straw[0])
        if in_ellipse(x + 0.5, y + 0.5, basket_cx, rim_cy + 0.2, rim_rx - 1.6, rim_ry - 0.9) and y <= 16:
            put(img, x, y, straw[0])

    # 3. Three continuous blunt wooden poles visible through the front weave gap
    poles = [
        (6.8, 8.5, 11.2, 25.0),
        (15.6, 7.8, 15.3, 26.0),
        (23.2, 9.8, 19.3, 25.0),
    ]

    for x1, y1, x2, y2 in poles:
        y_start = int(round(y1))
        y_end = int(round(y2))
        for py_i in range(y_start, y_end + 1):
            frac = (py_i - y1) / max(1.0, (y2 - y1))
            cx_p = x1 + frac * (x2 - x1)
            ix = int(round(cx_p)) - 1

            in_basket_cavity = py_i >= 18
            is_blunt_tip = py_i == y_end

            if not in_basket_cavity:
                put(img, ix - 1, py_i, cedar[0])
                put(img, ix, py_i, cedar[6] if ix < 17 else cedar[5])
                put(img, ix + 1, py_i, cedar[4] if ix < 17 else cedar[3])
                put(img, ix + 2, py_i, cedar[0])
            else:
                if is_blunt_tip:
                    put(img, ix, py_i, cedar[3])
                    put(img, ix + 1, py_i, cedar[2])
                    put(img, ix, py_i + 1, darkwood[0])
                    put(img, ix + 1, py_i + 1, darkwood[0])
                else:
                    put(img, ix, py_i, cedar[5] if ix != 15 else cedar[6])
                    put(img, ix + 1, py_i, cedar[3])
                    if get_a(img, ix - 1, py_i) == 255 and img.getpixel((ix - 1, py_i)) == darkwood[0]:
                        put(img, ix - 1, py_i, cedar[0])

    # 4. Front basket weave with a ragged center gap revealing the blunt poles
    front_basket_mask = set()
    front_rim_mask = set()

    for y in range(15, 30):
        for x in range(5, 27):
            px, py = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, (py - rim_cy) / (base_cy - rim_cy)))
            cur_rx = rim_rx + t * (base_rx - rim_rx) + 0.4 * math.sin(math.pi * t)
            cur_ry = rim_ry + t * (base_ry - rim_ry)

            if abs(px - basket_cx) > cur_rx:
                continue

            dx_n = (px - basket_cx) / cur_rx
            y_front_rim_top = rim_cy + (rim_ry - 1.3) * math.sqrt(
                max(0.0, 1.0 - min(1.0, ((px - basket_cx) / (rim_rx - 0.5)) ** 2))
            )
            y_front_rim_bot = y_front_rim_top + 2.2
            y_bot_edge = base_cy + cur_ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))

            if py < y_front_rim_top or py > y_bot_edge:
                continue

            in_gap = False
            if y_front_rim_bot < py < (y_bot_edge - 1.6):
                left_break = 9 if (y % 2 == 0) else 10
                right_break = 22 if (y % 2 == 1) else 21
                if left_break <= x <= right_break:
                    in_gap = True

            if in_gap:
                continue

            front_basket_mask.add((x, y))
            if py <= y_front_rim_bot:
                front_rim_mask.add((x, y))

    for (x, y) in front_basket_mask:
        px = x + 0.5
        light_x = (basket_cx - px) / rim_rx
        if (x, y) in front_rim_mask:
            braid = (x - y) % 3
            if light_x > 0.25:
                col = straw[5] if braid == 0 else (straw[4] if braid == 1 else straw[3])
            elif light_x > -0.25:
                col = straw[4] if braid == 0 else (straw[3] if braid == 1 else straw[2])
            else:
                col = straw[3] if braid == 0 else (straw[2] if braid == 1 else straw[1])
        else:
            row_phase = y % 2
            col_phase = (x + row_phase * 2) % 4
            is_knot = col_phase == 0
            if light_x > 0.35:
                col = straw[2] if is_knot else (straw[5] if row_phase == 0 else straw[4])
            elif light_x > -0.15:
                col = straw[1] if is_knot else (straw[4] if row_phase == 0 else straw[3])
            else:
                col = straw[1] if is_knot else (straw[2] if row_phase == 0 else straw[1])
        put(img, x, y, col)

    all_basket = front_basket_mask | back_rim_mask
    for (x, y) in front_basket_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_basket:
                if 9 <= x <= 22 and 20 <= y <= 27 and nx in range(9, 23) and ny == y:
                    put(img, x, y, straw[2] if (y % 2 == 0) else straw[0])
                else:
                    put(img, x, y, straw[0])
                break

    for (x, y) in front_rim_mask:
        if (x, y + 1) in front_basket_mask and (x, y + 1) not in front_rim_mask:
            put(img, x, y + 1, straw[1] if x < 14 else straw[0])

    # 5. Three broad red wooden arrowheads poking out at three distinct angles
    left_poly = [
        (1.2, 4.8),
        (8.8, 2.8),
        (8.2, 6.8),
        (6.6, 8.8),
        (3.4, 11.8),
    ]
    draw_thick_arrowhead(img, left_poly, (1, 1), (6, 7))

    center_poly = [
        (16.2, 0.8),
        (21.2, 8.6),
        (17.2, 8.4),
        (13.6, 8.0),
        (10.0, 7.6),
    ]
    draw_thick_arrowhead(img, center_poly, (0, 1), (15, 6))

    right_poly = [
        (30.4, 7.2),
        (24.6, 13.8),
        (22.4, 10.2),
        (23.0, 7.6),
        (22.4, 4.0),
    ]
    draw_thick_arrowhead(img, right_poly, (-1, 1), (24, 8))

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-giants-lantern-cap": make_giants_lantern_cap(),
        "fa-limestone-cask-husk": make_limestone_cask_husk(),
        "fa-cave-guideposts-basket": make_cave_guideposts_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()