import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

random.seed(42)

PALETTE_RAW = {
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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = set()
for ramp in PAL.values():
    for r, g, b, _ in ramp:
        VALID_RGBS.add((r, g, b))

def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)

def draw_thick_line(img, x0, y0, x1, y1, r, color):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / max(1, steps)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        fill_ellipse(img, x, y, r, r, color)

def draw_starwatch_telescope():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    yel = PAL["yellow"]
    gls = PAL["glass"]
    ink = PAL["ink"]

    fill_ellipse(img, 16, 27, 11, 3.2, ink[1])
    fill_ellipse(img, 16, 27, 8, 2.0, ink[0])

    for i in range(10):
        t = i / 9.0
        lx = int(round(17 + t * 8))
        ly = int(round(19 + t * 6))
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) <= 2:
                    c = yel[0] if (dx == 1 or dy == 1 or i == 9) else (yel[2] if dy == -1 else yel[1])
                    put_px(img, lx + dx, ly + dy, c)
    for dx in range(-2, 2):
        put_px(img, 25 + dx, 25, yel[0])
        put_px(img, 25 + dx, 24, yel[2])

    for i in range(11):
        t = i / 10.0
        lx = int(round(14 - t * 8))
        ly = int(round(19 + t * 8))
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) <= 2:
                    if dx == -1 or dy == -1:
                        c = yel[0] if (dx == -1 and dy == -1) else yel[3]
                    elif dx == 1 or dy == 1:
                        c = yel[0]
                    else:
                        c = yel[2]
                    put_px(img, lx + dx, ly + dy, c)
    for dx in range(-1, 3):
        put_px(img, 6 + dx, 28, yel[0])
        put_px(img, 6 + dx, 27, yel[3])
        put_px(img, 6 + dx, 26, yel[0])

    for s in range(6):
        cx = 5 + s * 0.8
        cy = 19 - s * 0.6
        rx = 2.2
        ry = 2.4
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 > 0.65:
                        c = yel[0] if s < 2 else navy[0]
                    else:
                        proj = (-dx + dy) * 0.707
                        if s < 2:
                            c = yel[4] if proj < -0.2 else (yel[2] if proj < 0.3 else yel[1])
                        else:
                            c = navy[4] if proj < -0.2 else (navy[2] if proj < 0.3 else navy[1])
                    put_px(img, x, y, c)
    put_px(img, 4, 19, gls[2])
    put_px(img, 5, 19, gls[4])
    put_px(img, 4, 20, gls[1])

    steps = 26
    for i in range(steps + 1):
        t = i / float(steps)
        cx = 9.0 + t * 11.5
        cy = 17.0 - t * 8.0
        r = 4.6 + t * 1.4
        rx = r * 0.92
        ry = r * 1.05

        is_rear_cap = (i <= 2)
        is_mid_band = (10 <= i <= 13)

        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    n_tl = dx * (-0.57) + dy * (-0.82)
                    if is_mid_band or is_rear_cap:
                        if d2 > 0.76:
                            c = yel[0]
                        elif n_tl > 0.45:
                            c = yel[5]
                        elif n_tl > 0.15:
                            c = yel[4]
                        elif n_tl > -0.25:
                            c = yel[3]
                        elif n_tl > -0.55:
                            c = yel[2]
                        else:
                            c = yel[1]
                    else:
                        if d2 > 0.76:
                            c = navy[0]
                        elif n_tl > 0.48:
                            c = navy[5]
                        elif n_tl > 0.18:
                            c = navy[4]
                        elif n_tl > -0.18:
                            c = navy[3]
                        elif n_tl > -0.52:
                            c = navy[2]
                        else:
                            c = navy[1]
                    put_px(img, x, y, c)

    for i in range(6):
        t = i / 5.0
        cx = 20.5 + t * 2.5
        cy = 9.0 - t * 1.8
        rx = 6.2 + t * 0.8
        ry = 6.8 + t * 0.8
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    n_tl = dx * (-0.57) + dy * (-0.82)
                    if d2 > 0.76:
                        c = yel[0]
                    elif n_tl > 0.45:
                        c = yel[5]
                    elif n_tl > 0.12:
                        c = yel[4]
                    elif n_tl > -0.25:
                        c = yel[3]
                    elif n_tl > -0.55:
                        c = yel[2]
                    else:
                        c = yel[1]
                    put_px(img, x, y, c)

    lcx, lcy = 23.2, 7.2
    lrx, lry = 4.6, 5.4
    for y in range(int(lcy - lry - 1), int(lcy + lry + 2)):
        for x in range(int(lcx - lrx - 1), int(lcx + lrx + 2)):
            dx = (x - lcx) / lrx
            dy = (y - lcy) / lry
            u = dx * 0.85 - dy * 0.52
            v = dx * 0.52 + dy * 0.85
            d2 = (u / 0.85) ** 2 + (v / 1.05) ** 2
            if d2 <= 1.0:
                if d2 > 0.78:
                    c = gls[1]
                else:
                    if u < -0.15 and v < -0.15:
                        c = gls[6]
                    elif u + v < 0.1:
                        c = gls[5]
                    elif u + v < 0.45:
                        c = gls[4]
                    else:
                        c = gls[3]
                put_px(img, x, y, c)

    put_px(img, 21, 5, PAL["white"][6])
    put_px(img, 22, 5, gls[6])
    put_px(img, 21, 6, gls[6])
    put_px(img, 24, 9, gls[5])

    for y in range(16, 21):
        for x in range(13, 18):
            if x == 13 or x == 17 or y == 20:
                put_px(img, x, y, yel[0])
            elif x == 14:
                put_px(img, x, y, yel[4])
            elif x == 15:
                put_px(img, x, y, yel[3])
            else:
                put_px(img, x, y, yel[1])

    for i in range(11):
        t = i / 10.0
        lx = int(round(15 + t * 2))
        ly = int(round(19 + t * 10))
        for dx in range(-1, 3):
            px, py = lx + dx, ly
            if dx == -1 or dx == 2 or i == 10:
                c = yel[0]
            elif dx == 0:
                c = yel[4] if i < 6 else yel[3]
            else:
                c = yel[2] if i < 6 else yel[1]
            put_px(img, px, py, c)
    for dx in range(-2, 3):
        put_px(img, 17 + dx, 29, yel[0])
        put_px(img, 17 + dx, 28, yel[3] if dx < 1 else yel[1])

    return img


def draw_wishing_bone():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]
    cream = PAL["cream"]
    yel = PAL["yellow"]

    plum = [ink[0], ink[1], rooftile[1], pink[1], pink[2]]

    fill_ellipse(img, 16, 28, 13, 3.2, ink[0])
    fill_ellipse(img, 16, 27, 12, 3.0, ink[1])

    for y in range(21, 29):
        for x in range(4, 28):
            dx = abs(x - 15.5)
            dy_bot = 28 - (dx * dx) / 38.0
            dy_top = 22 + (dx * dx) / 45.0
            if dy_top <= y <= dy_bot:
                if x == 4 or x == 27 or y >= int(dy_bot):
                    c = plum[0]
                elif x < 10:
                    c = plum[3]
                elif x < 18:
                    c = plum[2]
                elif x < 24:
                    c = plum[1]
                else:
                    c = plum[0]
                put_px(img, x, y, c)

    pcx, pcy = 15.5, 21.2
    prx, pry = 11.8, 3.6
    for y in range(int(pcy - pry - 1), int(pcy + pry + 2)):
        for x in range(int(pcx - prx - 1), int(pcx + prx + 2)):
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.84:
                    c = plum[0] if (dy < -0.3 or dx > 0.6) else plum[4]
                elif dx + dy < -0.25:
                    c = plum[4]
                elif dx + dy < 0.35:
                    c = plum[3]
                else:
                    c = plum[2]
                put_px(img, x, y, c)

    for sx in (8.5, 22.5):
        fill_ellipse(img, sx, 21.3, 3.2, 1.6, plum[0])
        fill_ellipse(img, sx, 21.1, 2.4, 1.1, plum[1])

    bone_mask = {}
    for y in range(1, 23):
        for x in range(3, 29):
            best_d = 999.0
            for s in range(30):
                t = s / 29.0
                bx = (1 - t) ** 2 * 8.5 + 2 * (1 - t) * t * 6.0 + t ** 2 * 15.0
                by = (1 - t) ** 2 * 21.2 + 2 * (1 - t) * t * 11.5 + t ** 2 * 6.0
                r = 2.1 + 0.7 * math.sin(t * math.pi)
                d = math.hypot(x - bx, y - by) / r
                if d < best_d:
                    best_d = d

            for s in range(30):
                t = s / 29.0
                bx = (1 - t) ** 2 * 22.5 + 2 * (1 - t) * t * 25.0 + t ** 2 * 16.0
                by = (1 - t) ** 2 * 21.2 + 2 * (1 - t) * t * 11.5 + t ** 2 * 6.0
                r = 2.1 + 0.7 * math.sin(t * math.pi)
                d = math.hypot(x - bx, y - by) / r
                if d < best_d:
                    best_d = d

            for kx, ky, krx, kry in [
                (15.5, 4.5, 4.2, 3.2),
                (13.8, 3.6, 2.5, 2.2),
                (17.4, 3.8, 2.5, 2.2),
            ]:
                d = math.hypot((x - kx) / krx, (y - ky) / kry)
                if d < best_d:
                    best_d = d

            if best_d <= 1.0:
                bone_mask[(x, y)] = best_d

    for (x, y), d in bone_mask.items():
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in bone_mask:
                is_outline = True
                break
        if is_outline:
            c = cream[0]
        else:
            left_in = (x - 1, y) in bone_mask and (x - 2, y) in bone_mask
            right_in = (x + 1, y) in bone_mask and (x + 2, y) in bone_mask
            top_in = (x, y - 1) in bone_mask and (x, y - 2) in bone_mask
            bot_in = (x, y + 1) in bone_mask and (x, y + 2) in bone_mask

            if y <= 5:
                if not top_in or x < 15:
                    c = cream[6]
                elif x < 17:
                    c = cream[5]
                else:
                    c = cream[4]
            else:
                if not left_in or not top_in:
                    c = cream[6] if x < 19 else cream[5]
                elif not right_in or not bot_in:
                    c = cream[2] if x > 15 else cream[3]
                else:
                    c = cream[5] if x < 16 else cream[4]
        put_px(img, x, y, c)

    put_px(img, 13, 3, cream[6])
    put_px(img, 14, 3, cream[6])
    put_px(img, 16, 3, cream[5])
    put_px(img, 14, 4, cream[6])

    for x in range(11, 21):
        dx = (x - 15.5) / 4.8
        if abs(dx) <= 1.0:
            y_curve = int(round(1.2 * (1.0 - dx * dx)))
            y_top = 5 + y_curve
            y_bot = 8 + y_curve
            for y in range(y_top, y_bot + 1):
                if x == 11 or x == 20 or y == y_top or y == y_bot:
                    c = yel[0]
                else:
                    if dx < -0.35:
                        c = yel[5]
                    elif dx < 0.05:
                        c = yel[4]
                    elif dx < 0.45:
                        c = yel[3]
                    else:
                        c = yel[1]
                    if y == y_top + 1 and -0.4 <= dx <= 0.2:
                        c = yel[5]
                put_px(img, x, y, c)

    return img


def draw_folded_paper_dragon():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    red = PAL["red"]
    cream = PAL["cream"]
    yel = PAL["yellow"]

    fill_ellipse(img, 16, 28, 12, 3.0, ink[1])
    fill_ellipse(img, 16, 28, 9, 2.0, ink[0])

    def draw_facet(pts, fill_col, outline_col, highlight_edge=None):
        mask = Image.new("L", (32, 32), 0)
        mdraw = ImageDraw.Draw(mask)
        mdraw.polygon(pts, fill=255)
        for y in range(32):
            for x in range(32):
                if mask.getpixel((x, y)) > 0:
                    is_edge = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if not (0 <= nx < 32 and 0 <= ny < 32) or mask.getpixel((nx, ny)) == 0:
                            is_edge = True
                            break
                    if is_edge:
                        put_px(img, x, y, outline_col)
                    else:
                        put_px(img, x, y, fill_col)
        if highlight_edge:
            x0, y0, x1, y1, hcol = highlight_edge
            steps = max(abs(x1 - x0), abs(y1 - y0))
            for i in range(1, steps):
                hx = int(round(x0 + (x1 - x0) * i / steps))
                hy = int(round(y0 + (y1 - y0) * i / steps))
                put_px(img, hx, hy, hcol)

    draw_facet([(19, 24), (29, 20), (27, 27), (19, 27)], red[2], red[0], (20, 24, 28, 21, red[4]))
    draw_facet([(24, 21), (30, 15), (29, 22)], red[3], red[0])

    draw_facet([(13, 16), (2, 4), (4, 18)], red[4], red[0], (12, 15, 3, 5, red[5]))
    draw_facet([(13, 16), (9, 3), (2, 4)], red[5], red[0])
    draw_thick_line(img, 3, 5, 11, 15, 0.5, red[2])

    draw_facet([(17, 16), (29, 4), (27, 18)], red[2], red[0], (18, 15, 28, 5, red[4]))
    draw_facet([(17, 16), (22, 3), (29, 4)], red[3], red[0])
    draw_thick_line(img, 28, 5, 19, 15, 0.5, red[1])

    draw_facet([(5, 22), (13, 19), (13, 27), (4, 27)], red[3], red[0])
    draw_facet([(5, 22), (12, 17), (14, 21), (7, 24)], red[4], red[0], (6, 22, 11, 18, red[5]))
    draw_facet([(6, 26), (12, 25), (12, 29), (5, 28)], red[4], red[0])

    draw_facet([(18, 19), (25, 22), (26, 27), (18, 27)], red[1], red[0])
    draw_facet([(17, 21), (19, 17), (25, 22), (23, 24)], red[2], red[0])
    draw_facet([(18, 25), (24, 26), (25, 28), (18, 29)], red[2], red[0])

    draw_facet([(9, 14), (14, 14), (13, 27), (8, 25)], red[3], red[0])
    draw_facet([(16, 14), (21, 14), (22, 25), (17, 27)], red[2], red[0])

    draw_facet([(12, 13), (15, 14), (15, 28), (11, 26)], cream[6], cream[0])
    draw_facet([(15, 14), (18, 13), (19, 26), (15, 28)], cream[4], cream[0])
    for cy in (17, 21, 25):
        put_px(img, 13, cy, cream[3])
        put_px(img, 14, cy + 1, cream[3])
        put_px(img, 15, cy + 1, cream[1])
        put_px(img, 16, cy + 1, cream[2])
        put_px(img, 17, cy, cream[2])

    draw_facet([(11, 8), (9, 3), (14, 7)], red[4], red[0])
    draw_facet([(19, 8), (21, 3), (16, 7)], red[2], red[0])

    draw_facet([(11, 7), (19, 7), (20, 12), (15, 14), (10, 12)], red[4], red[0])
    for y in range(8, 12):
        for x in range(12, 16):
            put_px(img, x, y, red[5])

    draw_facet([(10, 11), (15, 13), (15, 16), (9, 14)], red[3], red[0])
    draw_facet([(15, 13), (20, 11), (21, 14), (15, 16)], red[1], red[0])

    draw_facet([(12, 10), (18, 10), (17, 15), (13, 15)], red[4], red[0])
    for x in range(13, 16):
        put_px(img, x, 11, red[5])
        put_px(img, x, 12, red[4])
    for x in range(13, 17):
        put_px(img, x, 14, red[2])

    put_px(img, 11, 11, yel[5])
    put_px(img, 12, 11, ink[0])
    put_px(img, 18, 11, yel[4])
    put_px(img, 19, 11, ink[0])

    return img


def verify_sprite(img, sprite_id):
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid size {img.size}, expected (32, 32)")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-starwatch-telescope": draw_starwatch_telescope(),
        "fa-wishing-bone": draw_wishing_bone(),
        "fa-folded-paper-dragon": draw_folded_paper_dragon(),
    }

    for sid, img in sprites.items():
        verify_sprite(img, sid)
        out_path = os.path.join(out_dir, f"{sid}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()