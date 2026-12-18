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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def set_px(img, x, y, color):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), color)


def get_px(img, x, y):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        return img.getpixel((ix, iy))
    return (0, 0, 0, 0)


def draw_oak_foot(img, x0, x1, y_top, y_bot, right_shade=False):
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    span = max(1, x1 - x0)
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y == y_bot:
                if x == x0 or x == x1:
                    continue
                set_px(img, x, y, wood[0])
            elif x == x0 or x == x1:
                set_px(img, x, y, wood[0])
            else:
                t = (x - x0) / span
                if right_shade:
                    if t <= 0.34:
                        col = cedar[4]
                    elif t <= 0.62:
                        col = cedar[3]
                    else:
                        col = wood[3]
                else:
                    if t <= 0.30:
                        col = cedar[5]
                    elif t <= 0.56:
                        col = cedar[4]
                    elif t <= 0.78:
                        col = cedar[3]
                    else:
                        col = wood[3]
                if y == y_bot - 1 and col in (cedar[5], cedar[4]):
                    col = cedar[3]
                set_px(img, x, y, col)
    grain_x = x0 + 2 if (x1 - x0) >= 4 else x0 + 1
    if y_bot - 3 > y_top:
        set_px(img, grain_x, y_bot - 3, wood[4])


def point_in_tri(px, py, ax, ay, bx, by, cx, cy):
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def draw_cucumber_slice_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    midori = PAL["midori"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow on the ground
    for y in range(23, 31):
        for x in range(2, 30):
            d_main = ((x - 15.5) / 11.2) ** 2 + ((y - 26.8) / 2.6) ** 2
            d_left = ((x - 7.0) / 3.3) ** 2 + ((y - 26.2) / 1.4) ** 2
            d_right = ((x - 24.0) / 3.3) ** 2 + ((y - 26.2) / 1.4) ** 2
            d_front = ((x - 15.5) / 3.9) ** 2 + ((y - 28.6) / 1.5) ** 2
            d = min(d_main, d_left, d_right, d_front)
            if d <= 0.58:
                set_px(img, x, y, ink[0])
            elif d <= 1.0:
                set_px(img, x, y, ink[1])

    # 2. Three short oak legs underneath the cucumber slice
    draw_oak_foot(img, 5, 9, 18, 26, right_shade=False)
    draw_oak_foot(img, 22, 26, 18, 26, right_shade=True)
    draw_oak_foot(img, 13, 18, 20, 28, right_shade=False)

    wood_interior = {cedar[5], cedar[4], cedar[3], wood[4], wood[3]}

    # 3. Thick cucumber slice body with vertical green ridges on the front face
    cx, cy_top, rx, ry = 15.5, 8.0, 13.5, 5.5
    cy_bot, ry_bot = 16.4, 5.6

    bot_edges = {}
    for x in range(2, 30):
        nx = (x - cx) / rx
        span = math.sqrt(max(0.0, 1.0 - nx * nx))
        scallop = 0.65 if (4 <= x <= 26 and x % 3 == 1) else 0.0
        bot_edges[x] = int(round(cy_bot + ry_bot * span + scallop))

    for x in range(2, 30):
        nx = (x - cx) / rx
        span = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_front_top = cy_top + ry * span
        y_wall_top = int(round(cy_top))
        y_bot = bot_edges[x]

        # Cast overhang shadow from the cucumber seat onto the oak legs
        for dy_s, s_col in ((1, wood[1]), (2, wood[2])):
            cur = get_px(img, x, y_bot + dy_s)
            if cur in wood_interior:
                set_px(img, x, y_bot + dy_s, s_col)

        prev_bot = bot_edges.get(x - 1, y_wall_top)
        next_bot = bot_edges.get(x + 1, y_wall_top)

        for y in range(y_wall_top, y_bot + 1):
            is_side_outline = (x == 2 or x == 29)
            is_bot_outline = (y == y_bot) or (y > prev_bot) or (y > next_bot)
            if is_side_outline or is_bot_outline:
                set_px(img, x, y, fol[0])
            else:
                if x <= 10:
                    base_idx = 4
                elif x <= 19:
                    base_idx = 3
                elif x <= 25:
                    base_idx = 2
                else:
                    base_idx = 1

                if x % 3 == 1:
                    idx = min(5, base_idx + 1)
                elif x % 3 == 0:
                    idx = base_idx
                else:
                    idx = max(1, base_idx - 1)

                if y == y_bot - 1:
                    idx = max(1, idx - 1)
                elif y <= int(round(y_front_top)) + 2 and x <= 17 and x % 3 == 1:
                    idx = min(5, idx + 1)

                set_px(img, x, y, fol[idx])

    # Small raised cucumber skin bumps along lit ridges
    for bx, by, bcol in (
        (4, 13, fol[6]),
        (7, 15, fol[6]),
        (10, 17, fol[6]),
        (13, 16, fol[5]),
        (16, 18, fol[5]),
        (19, 17, fol[4]),
    ):
        set_px(img, bx, by, bcol)

    # 4. Top oval cut face of the cucumber slice
    top_mask = set()
    for y in range(1, 16):
        for x in range(1, 31):
            if ((x - cx) / rx) ** 2 + ((y - cy_top) / ry) ** 2 <= 1.0:
                top_mask.add((x, y))

    top_border = {
        (x, y)
        for (x, y) in top_mask
        if any((x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }

    for (x, y) in top_mask:
        dx = (x - cx) / rx
        dy = (y - cy_top) / ry
        r = math.sqrt(dx * dx + dy * dy)
        if (x, y) in top_border:
            if y <= 8 or x in (2, 29):
                set_px(img, x, y, fol[0])
            else:
                if x <= 13:
                    set_px(img, x, y, fol[5])
                elif x <= 21:
                    set_px(img, x, y, fol[4])
                else:
                    set_px(img, x, y, fol[3])
        elif r >= 0.84:
            if dx + dy < -0.1:
                set_px(img, x, y, fol[4])
            elif dx + dy < 0.45:
                set_px(img, x, y, fol[3])
            else:
                set_px(img, x, y, fol[2])
        elif r >= 0.68:
            if dx + dy < -0.25:
                set_px(img, x, y, fol[6])
            elif dx + dy < 0.35:
                set_px(img, x, y, moss[5])
            else:
                set_px(img, x, y, midori[6])
        else:
            lit_val = dx * 0.6 + dy * 0.8
            if lit_val < -0.16:
                set_px(img, x, y, cream[5])
            elif lit_val < 0.28:
                set_px(img, x, y, midori[7])
            else:
                set_px(img, x, y, midori[6])

    # Delicate carpel center junction
    set_px(img, 15, 8, midori[6])
    set_px(img, 16, 8, midori[6])

    # 5. Three pale seed clusters nestled in watery olive-green locules
    # Cluster 1: Top-left
    tl_edge = [(8, 6), (12, 6), (8, 8), (13, 8), (13, 7)]
    tl_core = [
        (9, 6), (10, 6), (11, 6),
        (8, 7), (9, 7), (10, 7), (11, 7), (12, 7),
        (9, 8), (10, 8), (11, 8), (12, 8),
    ]
    for px, py in tl_edge:
        set_px(img, px, py, moss[4])
    for px, py in tl_core:
        set_px(img, px, py, moss[3])
    for (sx1, sy1), (sx2, sy2) in (
        ((10, 6), (11, 6)),
        ((8, 7), (9, 7)),
        ((11, 8), (12, 8)),
    ):
        set_px(img, sx1, sy1, cream[6])
        set_px(img, sx2, sy2, cream[5])

    # Cluster 2: Top-right
    for px, py in tl_edge:
        set_px(img, 31 - px, py, moss[4])
    for px, py in tl_core:
        set_px(img, 31 - px, py, midori[4] if (31 - px) >= 22 else moss[3])
    for (sx1, sy1), (sx2, sy2) in (
        ((21, 6), (20, 6)),
        ((23, 7), (22, 7)),
        ((20, 8), (19, 8)),
    ):
        set_px(img, sx1, sy1, cream[6])
        set_px(img, sx2, sy2, cream[5])

    # Cluster 3: Front-bottom
    fb_edge = [(13, 9), (18, 9), (13, 11), (18, 11), (14, 12), (17, 12)]
    fb_core = [
        (14, 9), (15, 9), (16, 9), (17, 9),
        (13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10),
        (14, 11), (15, 11), (16, 11), (17, 11),
        (15, 12), (16, 12),
    ]
    for px, py in fb_edge:
        set_px(img, px, py, moss[4])
    for px, py in fb_core:
        set_px(img, px, py, moss[3])
    for (sx1, sy1), (sx2, sy2) in (
        ((13, 10), (14, 10)),
        ((18, 10), (17, 10)),
        ((15, 11), (16, 11)),
    ):
        set_px(img, sx1, sy1, cream[6])
        set_px(img, sx2, sy2, cream[5])

    return img


def draw_pompon_marigold():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    fol = PAL["foliage"]
    org = PAL["orange"]
    yel = PAL["yellow"]

    # 1. Soft ground contact shadow close to the soil
    for y in range(12, 16):
        for x in range(1, 31):
            d = ((x - 15.5) / 13.8) ** 2 + ((y - 13.9) / 1.7) ** 2
            if d <= 0.56:
                set_px(img, x, y, ink[0])
            elif d <= 1.0:
                set_px(img, x, y, ink[1])

    # 2. Jagged serrated green collar hugging the base
    spikes = [
        (1, 8, 4, 7, 5, 10),
        (1, 11, 5, 9, 6, 12),
        (3, 13, 6, 10, 8, 13),
        (6, 14, 7, 11, 10, 13),
        (10, 14, 9, 10, 13, 13),
        (14, 14, 12, 11, 16, 13),
        (17, 14, 15, 13, 19, 11),
        (21, 14, 18, 13, 22, 10),
        (25, 14, 21, 13, 24, 11),
        (28, 13, 23, 13, 25, 10),
        (30, 11, 25, 12, 26, 9),
        (30, 8, 26, 10, 27, 7),
    ]
    collar_mask = set()
    for y in range(6, 15):
        for x in range(1, 31):
            in_base = ((x - 15.5) / 12.2) ** 2 + ((y - 11.2) / 2.5) ** 2 <= 1.0
            in_spike = any(point_in_tri(x, y, *tri) for tri in spikes)
            if in_base or in_spike:
                collar_mask.add((x, y))

    collar_border = {
        (x, y)
        for (x, y) in collar_mask
        if any((x + dx, y + dy) not in collar_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }

    for (x, y) in collar_mask:
        if (x, y) in collar_border:
            set_px(img, x, y, fol[0])
        else:
            if y <= 11 and 5 <= x <= 26:
                set_px(img, x, y, fol[1] if x >= 11 else fol[2])
            else:
                if x <= 11:
                    set_px(img, x, y, fol[5] if (x + y) % 2 == 0 else fol[4])
                elif x <= 21:
                    set_px(img, x, y, fol[4] if y >= 13 else fol[3])
                else:
                    set_px(img, x, y, fol[3] if y >= 13 else fol[2])

    # 3. Three oversized pompon marigold heads forming a low scalloped crown
    def paint_bloom(cx, cy, rx, ry, shade_shift):
        mask = set()
        for y in range(0, 14):
            for x in range(1, 31):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                theta = math.atan2(dy, dx)
                lim = 1.0 + 0.055 * math.cos(7.0 * theta)
                if math.sqrt(dx * dx + dy * dy) <= lim:
                    mask.add((x, y))

        border = {
            (x, y)
            for (x, y) in mask
            if any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        }

        eye_x, eye_y = cx - 0.3, cy - 1.3
        for (x, y) in mask:
            if (x, y) in border:
                set_px(img, x, y, org[0])
                continue

            dx = (x - cx) / rx
            dy = (y - cy) / ry
            edx = (x - eye_x) / rx
            edy = ((y - eye_y) * 1.2) / ry
            er = math.sqrt(edx * edx + edy * edy)
            ang = math.atan2(edy, edx)

            lit = -0.58 * dx - 0.72 * dy - shade_shift
            ruffle = math.sin(er * 10.5 + 0.7 * math.cos(5.0 * ang))

            if er < 0.22:
                set_px(img, x, y, org[2] if lit >= 0 else org[1])
            elif er < 0.44:
                if lit > 0.12:
                    set_px(img, x, y, yel[4] if ruffle >= 0 else org[5])
                else:
                    set_px(img, x, y, org[4] if ruffle >= -0.1 else org[3])
            else:
                if lit > 0.35:
                    idx = 5 if ruffle > 0.1 else 4
                elif lit > 0.0:
                    idx = 4 if ruffle > 0.2 else (2 if ruffle < -0.35 else 3)
                elif lit > -0.35:
                    idx = 3 if ruffle > 0.25 else (1 if ruffle < -0.3 else 2)
                else:
                    idx = 2 if ruffle > 0.3 else 1
                set_px(img, x, y, org[idx])

    paint_bloom(6.3, 6.6, 4.5, 4.4, shade_shift=-0.04)
    paint_bloom(24.7, 6.6, 4.5, 4.4, shade_shift=0.12)
    paint_bloom(15.5, 5.8, 4.9, 4.7, shade_shift=0.02)

    # 4. Crisp dark gaps and deep sepal pockets between the three blooms
    for gx_left, gx_right in ((10, 11), (20, 21)):
        for y in range(4, 10):
            set_px(img, gx_left, y, org[0])
            if y >= 5:
                set_px(img, gx_right, y, org[0])
        # Tucked darker petal fold bordering each cleft
        for y in range(5, 9):
            if get_px(img, gx_left - 1, y) in (org[4], org[5]):
                set_px(img, gx_left - 1, y, org[2])
            if get_px(img, gx_right + 1, y) in (org[4], org[5]):
                set_px(img, gx_right + 1, y, org[3])
        # Deep foliage pocket at base of cleft
        set_px(img, gx_left, 10, fol[0])
        set_px(img, gx_right, 10, fol[0])
        set_px(img, gx_left, 11, fol[3])
        set_px(img, gx_right, 11, fol[2])

    return img


def draw_pepper_ripening_ring():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    fol = PAL["foliage"]

    # 1. Soft ground contact shadow beneath the wheel and three feet
    for y in range(23, 31):
        for x in range(2, 30):
            d_wheel = ((x - 15.5) / 11.8) ** 2 + ((y - 26.4) / 2.8) ** 2
            d_fl = ((x - 6.0) / 3.3) ** 2 + ((y - 26.2) / 1.4) ** 2
            d_fr = ((x - 25.0) / 3.3) ** 2 + ((y - 26.2) / 1.4) ** 2
            d_fc = ((x - 15.5) / 3.9) ** 2 + ((y - 28.8) / 1.5) ** 2
            d = min(d_wheel, d_fl, d_fr, d_fc)
            if d <= 0.58:
                set_px(img, x, y, ink[0])
            elif d <= 1.0:
                set_px(img, x, y, ink[1])

    # 2. Three short wooden feet supporting the flat-lying wheel
    draw_oak_foot(img, 4, 8, 19, 26, right_shade=False)
    draw_oak_foot(img, 23, 27, 19, 26, right_shade=True)
    draw_oak_foot(img, 13, 18, 21, 29, right_shade=False)

    wood_interior = {cedar[5], cedar[4], cedar[3], wood[4], wood[3]}

    # 3. Low wooden wheel front rim face
    cx, cy_top, rx, ry = 15.5, 9.8, 13.5, 5.8
    cy_bot, ry_bot = 15.8, 5.8

    wheel_bots = {}
    for x in range(2, 30):
        nx = (x - cx) / rx
        span = math.sqrt(max(0.0, 1.0 - nx * nx))
        wheel_bots[x] = int(round(cy_bot + ry_bot * span))

    for x in range(2, 30):
        nx = (x - cx) / rx
        span = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_front_top = cy_top + ry * span
        y_wall_top = int(round(cy_top))
        y_bot = wheel_bots[x]

        for dy_s, s_col in ((1, wood[1]), (2, wood[2])):
            cur = get_px(img, x, y_bot + dy_s)
            if cur in wood_interior:
                set_px(img, x, y_bot + dy_s, s_col)

        prev_bot = wheel_bots.get(x - 1, y_wall_top)
        next_bot = wheel_bots.get(x + 1, y_wall_top)
        y_groove = int(round(y_front_top + (y_bot - y_front_top) * 0.52))

        for y in range(y_wall_top, y_bot + 1):
            is_side = (x == 2 or x == 29)
            is_bot = (y == y_bot) or (y > prev_bot) or (y > next_bot)
            if is_side or is_bot:
                set_px(img, x, y, wood[0])
            else:
                if x <= 9:
                    col = wood[3] if y == y_bot - 1 else cedar[4]
                elif x <= 17:
                    col = wood[3] if y == y_bot - 1 else cedar[3]
                elif x <= 23:
                    col = wood[2] if y == y_bot - 1 else wood[4]
                else:
                    col = wood[1] if y == y_bot - 1 else wood[2]

                if y == y_groove and y_front_top + 1 <= y <= y_bot - 2:
                    col = wood[2] if x <= 14 else wood[1]
                elif y == y_groove + 1 and 4 <= x <= 15 and y <= y_bot - 2:
                    col = cedar[5] if x <= 9 else cedar[4]

                if x in (7, 13, 19, 25) and y >= int(round(y_front_top)):
                    col = wood[2] if x <= 13 else wood[1]

                set_px(img, x, y, col)

    # 4. Flat wooden wheel top deck and open central hub
    top_mask = set()
    for y in range(3, 18):
        for x in range(1, 31):
            if ((x - cx) / rx) ** 2 + ((y - cy_top) / ry) ** 2 <= 1.0:
                top_mask.add((x, y))

    top_border = {
        (x, y)
        for (x, y) in top_mask
        if any((x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }

    spoke_angles = [math.radians(a) for a in (33, 90, 147, 213, 270, 327)]

    for (x, y) in top_mask:
        dx = (x - cx) / rx
        dy = (y - cy_top) / ry
        r = math.sqrt(dx * dx + dy * dy)
        if (x, y) in top_border:
            if y <= 10 or x in (2, 29):
                set_px(img, x, y, wood[0])
            else:
                if x <= 13:
                    set_px(img, x, y, cedar[5])
                elif x <= 21:
                    set_px(img, x, y, cedar[4])
                else:
                    set_px(img, x, y, cedar[3])
        elif r >= 0.85:
            if dx + dy < -0.1:
                set_px(img, x, y, cedar[5])
            elif dx + dy < 0.45:
                set_px(img, x, y, cedar[4])
            else:
                set_px(img, x, y, cedar[3])
        elif r >= 0.80:
            set_px(img, x, y, cedar[3] if dx + dy < 0.2 else wood[4])
        elif r <= 0.34:
            # Raised wooden hub collar around the open center hole
            if dx + dy < -0.05:
                set_px(img, x, y, cedar[5])
            elif dx + dy < 0.25:
                set_px(img, x, y, cedar[4])
            else:
                set_px(img, x, y, wood[3])
        else:
            lit_val = dx * 0.55 + dy * 0.75
            if lit_val < -0.16:
                col = cedar[4]
            elif lit_val < 0.25:
                col = cedar[3]
            else:
                col = wood[4]

            ang = math.atan2(dy, dx) % (2.0 * math.pi)
            if any(abs((ang - sa + math.pi) % (2.0 * math.pi) - math.pi) < 0.06 for sa in spoke_angles):
                col = wood[3]
            set_px(img, x, y, col)

    # Carve open hub hole right through the center of the wheel
    for hx in range(14, 18):
        set_px(img, hx, 8, wood[0])
    set_px(img, 13, 9, wood[0])
    set_px(img, 14, 9, wood[1])
    set_px(img, 15, 9, wood[1])
    set_px(img, 16, 9, wood[2])
    set_px(img, 17, 9, wood[2])
    set_px(img, 18, 9, wood[0])
    set_px(img, 13, 10, wood[0])
    for hx in range(14, 18):
        set_px(img, hx, 10, ink[0])
    set_px(img, 18, 10, wood[0])
    set_px(img, 14, 11, wood[0])
    set_px(img, 15, 11, ink[0])
    set_px(img, 16, 11, ink[0])
    set_px(img, 17, 11, wood[0])

    # 5. Broad red peppers arranged around the rim, curved tips pointing inward
    aspect = ry / rx
    pepper_angles_deg = [246, 294, 180, 0, 114, 66]
    deck_shades = {cedar[5], cedar[4], cedar[3], wood[4], wood[3]}

    for deg in pepper_angles_deg:
        theta0 = math.radians(deg)
        samples = []
        steps = 40
        for i in range(steps + 1):
            s = i / steps
            r_s = 11.2 - 5.7 * s
            th_s = theta0 + 0.38 * (s ** 1.6)
            u_s = r_s * math.cos(th_s)
            v_s = r_s * math.sin(th_s)
            if s < 0.22:
                w_px = 1.25 + 0.50 * (s / 0.22)
            elif s <= 0.46:
                w_px = 1.75 - 0.15 * ((s - 0.22) / 0.24)
            else:
                t_s = (s - 0.46) / 0.54
                w_px = 1.60 * ((1.0 - t_s) ** 0.85) + 0.35
            z_lift = 1.15 * (w_px / 1.75)
            sx = cx + u_s
            sy = cy_top + v_s * aspect - z_lift * 0.45
            samples.append((s, sx, sy, w_px))

        interior = {}
        for py in range(2, 20):
            for px in range(2, 30):
                best_ratio = 999.0
                best_sample = None
                for s, sx, sy, w_px in samples:
                    ddx = px - sx
                    ddy = (py - sy) / 0.84
                    dist = math.sqrt(ddx * ddx + ddy * ddy)
                    ratio = dist / w_px
                    if ratio < best_ratio:
                        best_ratio = ratio
                        best_sample = (s, sx, sy, w_px, ddx, ddy)
                if best_ratio <= 1.0 and best_sample is not None:
                    interior[(px, py)] = (best_ratio, best_sample)

        # Ensure sharp curved inward-pointing red tip pixels are preserved
        for tip_idx in (-1, -4):
            ts, tsx, tsy, tw = samples[tip_idx]
            tpt = (int(round(tsx)), int(round(tsy)))
            if tpt not in interior:
                interior[tpt] = (0.45, (ts, tsx, tsy, tw, 0.0, 0.0))

        outline = set()
        for (px, py) in interior:
            for ox, oy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if (ox, oy) not in interior:
                    outline.add((ox, oy))

        # Cast 1px contact shadow onto wooden wheel deck
        for (ox, oy) in outline:
            sh_pt = (ox + 1, oy + 1)
            if sh_pt not in interior and sh_pt not in outline:
                if get_px(img, sh_pt[0], sh_pt[1]) in deck_shades:
                    set_px(img, sh_pt[0], sh_pt[1], wood[2])

        for (ox, oy) in outline:
            set_px(img, ox, oy, red[0])

        for (px, py), (ratio, (s, sx, sy, w_px, ddx, ddy)) in interior.items():
            nx_p = ddx / max(0.35, w_px)
            ny_p = ddy / max(0.35, w_px)
            nz_p = math.sqrt(max(0.0, 1.0 - min(1.0, nx_p * nx_p + ny_p * ny_p)))
            dot = -0.55 * nx_p - 0.62 * ny_p + 0.56 * nz_p
            if dot > 0.78 and 0.12 <= s <= 0.52:
                col = red[5]
            elif dot > 0.50:
                col = red[4]
            elif dot > 0.18:
                col = red[3]
            elif dot > -0.14:
                col = red[2]
            else:
                col = red[1]
            set_px(img, px, py, col)

        # Green calyx cap and tiny stem at the outer shoulder of each pepper
        ix = int(round(cx + 10.9 * math.cos(theta0)))
        iy = int(round(cy_top + 10.9 * math.sin(theta0) * aspect - 0.5))
        cx_cal = int(round(cx + 11.7 * math.cos(theta0)))
        cy_cal = int(round(cy_top + 11.7 * math.sin(theta0) * aspect - 0.5))
        ox_cal = int(round(cx + 12.4 * math.cos(theta0)))
        oy_cal = int(round(cy_top + 12.4 * math.sin(theta0) * aspect - 0.4))

        set_px(img, ix, iy, fol[4])
        set_px(img, cx_cal, cy_cal, fol[5] if (math.cos(theta0) + math.sin(theta0) < 0.2) else fol[3])
        if (ox_cal, oy_cal) != (cx_cal, cy_cal):
            set_px(img, ox_cal, oy_cal, fol[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to keep explicit PIL drawing import clean and ready
    _ = ImageDraw

    sprites = [
        ("fa-garden-cucumber-slice-seat", (32, 32), draw_cucumber_slice_seat()),
        ("fa-garden-pompon-marigold", (32, 16), draw_pompon_marigold()),
        ("fa-garden-pepper-ripening-ring", (32, 32), draw_pepper_ripening_ring()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()