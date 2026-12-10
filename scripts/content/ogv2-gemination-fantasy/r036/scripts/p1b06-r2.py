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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def is_mask_edge(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def line_px(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pset(img, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def draw_ember_wheelbarrow():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    steel = PAL["steel"]
    wood = PAL["wood"]
    kuro = PAL["kuro"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 12, 18, 25, pave[0])
    hline(img, 13, 17, 25, ink[0])
    hline(img, 13, 17, 26, pave[0])

    hline(img, 17, 24, 28, pave[0])
    hline(img, 16, 25, 29, pave[0])
    hline(img, 18, 23, 29, ink[0])
    hline(img, 17, 24, 30, pave[0])

    hline(img, 35, 44, 28, pave[0])
    hline(img, 34, 45, 29, pave[0])
    hline(img, 36, 43, 29, ink[0])
    hline(img, 36, 44, 30, pave[0])

    # 2. Far wooden handle (top-left, in 3/4 view behind near handle)
    hline(img, 4, 12, 7, wood[0])
    pset(img, 3, 8, wood[0])
    hline(img, 4, 11, 8, wood[5])
    pset(img, 12, 8, wood[3])
    pset(img, 3, 9, wood[0])
    hline(img, 4, 12, 9, wood[2])
    hline(img, 4, 12, 10, wood[0])

    # 3. Far rear iron foot (V-brace under far side of tray)
    for dy in range(18, 25):
        lx = 13 + (dy - 18) // 4
        rx = 18 - (dy - 18) // 3
        pset(img, lx, dy, steel[0])
        pset(img, lx + 1, dy, steel[2])
        pset(img, rx, dy, steel[1])
        pset(img, rx + 1, dy, steel[0])
    hline(img, 13, 17, 24, steel[2])
    pset(img, 13, 24, steel[0])
    pset(img, 17, 24, steel[0])
    hline(img, 13, 17, 25, steel[0])

    # Far iron axle arm behind wheel
    line_px(img, 33, 17, 39, 21, steel[0])
    line_px(img, 33, 18, 39, 22, steel[2])

    # 4. Solid black wheel beneath the nose (x=35..45, y=19..29)
    cx_w, cy_w = 40.3, 24.0
    rx_w, ry_w = 4.7, 4.7
    wheel_mask = set()
    for y in range(18, 30):
        for x in range(34, 47):
            d_front = ((x - (cx_w + 0.3)) / rx_w) ** 2 + ((y - cy_w) / ry_w) ** 2
            d_back = ((x - (cx_w - 0.8)) / rx_w) ** 2 + ((y - (cy_w - 0.2)) / ry_w) ** 2
            if d_front <= 1.0 or d_back <= 1.0:
                wheel_mask.add((x, y))

    for (x, y) in wheel_mask:
        if is_mask_edge(wheel_mask, x, y):
            pset(img, x, y, kuro[0])
        else:
            d_front = ((x - (cx_w + 0.3)) / (rx_w - 0.8)) ** 2 + ((y - cy_w) / (ry_w - 0.8)) ** 2
            if d_front > 1.0:
                if x + y < 60:
                    pset(img, x, y, kuro[3])
                else:
                    pset(img, x, y, kuro[2])
            else:
                if (x - 41) + (y - 24) >= 3:
                    pset(img, x, y, kuro[0])
                elif 0.68 <= d_front <= 1.0 and (x + y <= 63):
                    pset(img, x, y, kuro[2])
                else:
                    pset(img, x, y, kuro[1])

    # Wheel hub boss
    for hx in range(39, 43):
        for hy in range(23, 26):
            pset(img, hx, hy, kuro[0])
    pset(img, 40, 23, steel[5])
    pset(img, 41, 23, steel[3])
    pset(img, 40, 24, steel[4])
    pset(img, 41, 24, steel[1])

    # 5. Tray far rim and interior back wall (3/4 shallow basin)
    draw.polygon([(11, 13), (13, 8), (39, 6), (44, 8), (43, 13), (29, 16), (11, 15)], fill=steel[1])
    for x in range(13, 41):
        ry = 8 if x < 20 else (7 if x < 31 else 6)
        pset(img, x, ry - 1, steel[0])
        pset(img, x, ry, steel[5] if x < 33 else steel[4])
        pset(img, x, ry + 1, steel[2])
    line_px(img, 10, 13, 13, 7, steel[0])
    line_px(img, 11, 13, 14, 8, steel[4])
    line_px(img, 12, 13, 15, 9, steel[2])

    # 6. Heaped glowing orange embers rising high above tray and scalloped front lip
    ember_top = {}
    profile = [
        (13, 11), (14, 10), (15, 8), (16, 7), (17, 7), (18, 6), (19, 5), (20, 5),
        (21, 5), (22, 4), (23, 4), (24, 4), (25, 3), (26, 3), (27, 3), (28, 3),
        (29, 4), (30, 3), (31, 3), (32, 4), (33, 4), (34, 4), (35, 5), (36, 5),
        (37, 5), (38, 6), (39, 6), (40, 6), (41, 7), (42, 7), (43, 8),
    ]
    for x, ty in profile:
        ember_top[x] = ty

    ember_pixels = set()
    for x, ty in ember_top.items():
        by = 15 if x < 34 else max(9, 16 - (x - 33))
        for y in range(ty, by + 1):
            ember_pixels.add((x, y))

    for (x, y) in sorted(ember_pixels):
        ty = ember_top[x]
        is_top_outline = (
            (x, y - 1) not in ember_pixels
            or (x - 1, y) not in ember_pixels
            or (x + 1, y) not in ember_pixels
        )
        depth = y - ty
        if is_top_outline and y <= ty + 1:
            pset(img, x, y, orange[0] if (x + y) % 3 != 0 else brick[0])
        elif depth == 1:
            pset(img, x, y, orange[2] if (x * 3 + y) % 2 == 0 else brick[3])
        elif depth <= 3:
            c = [orange[2], orange[3], orange[4], brick[3]][(x * 5 + y * 3 + rng.randint(0, 1)) % 4]
            pset(img, x, y, c)
        else:
            c = [orange[3], orange[4], orange[5], yellow[4]][(x * 7 + y * 2) % 4]
            pset(img, x, y, c)

    hot_veins = [
        (18, 9), (19, 9), (20, 10), (22, 7), (23, 8), (24, 8), (26, 6), (27, 7),
        (25, 11), (26, 11), (27, 10), (29, 8), (30, 9), (31, 8), (30, 11), (31, 11),
        (32, 12), (33, 12), (33, 13), (34, 9), (35, 9), (35, 10), (36, 11), (37, 11),
        (36, 7), (38, 8), (39, 8), (38, 10), (40, 9), (41, 9), (21, 12), (22, 13),
    ]
    for hx, hy in hot_veins:
        if (hx, hy) in ember_pixels:
            pset(img, hx, hy, orange[5])

    yellow_cores = [
        (23, 8), (26, 11), (30, 11), (32, 12), (33, 13), (35, 10), (36, 11),
        (37, 11), (39, 9), (40, 9), (29, 12), (27, 7), (20, 10),
    ]
    for yx, yy in yellow_cores:
        if (yx, yy) in ember_pixels:
            pset(img, yx, yy, yellow[4] if (yx + yy) % 2 == 0 else yellow[5])

    coal_caps = [
        (17, 8), (18, 8), (21, 6), (22, 6), (25, 5), (26, 5), (28, 5), (29, 6),
        (32, 6), (33, 6), (34, 7), (23, 10), (24, 10), (16, 11), (17, 11), (31, 5),
    ]
    for cx_c, cy_c in coal_caps:
        if (cx_c, cy_c) in ember_pixels:
            pset(img, cx_c, cy_c, brick[2] if (cx_c + cy_c) % 2 == 0 else asphalt[1])

    # 7. Shallow iron tray near side wall (x=10..28) and scalloped front lip (x=29..45)
    for x in range(10, 29):
        t = (x - 10) / 18.0
        y_top = int(round(13.0 + 2.0 * t))
        y_bot = int(round(18.0 + 2.0 * t))
        if x == 10:
            vline(img, x, y_top, y_bot - 1, steel[0])
            continue
        if x == 11:
            vline(img, x, y_top, y_bot, steel[0])
            pset(img, x, y_top + 1, steel[4])
            pset(img, x, y_top + 2, steel[3])
            continue
        pset(img, x, y_top, steel[0])
        pset(img, x, y_top + 1, steel[5] if x < 24 else steel[6])
        for y in range(y_top + 2, y_bot):
            shade = steel[3] if y == y_top + 2 else steel[2]
            pset(img, x, y, shade)
        pset(img, x, y_bot, steel[0])

    for rx_r in (14, 19, 24, 28):
        ry_r = int(round(13.0 + 2.0 * ((rx_r - 10) / 18.0))) + 3
        pset(img, rx_r, ry_r, steel[5])
        pset(img, rx_r + 1, ry_r, steel[1])

    scallop_top = {
        29: 15,
        30: 13, 31: 13, 32: 14,
        33: 14, 34: 11, 35: 11, 36: 13,
        37: 12, 38: 9,  39: 9,  40: 11,
        41: 10, 42: 7,  43: 7,  44: 8,
        45: 9,
    }
    scallop_bot = {
        29: 20, 30: 20, 31: 19, 32: 19, 33: 18, 34: 18, 35: 17, 36: 17,
        37: 16, 38: 16, 39: 15, 40: 15, 41: 14, 42: 13, 43: 13, 44: 12, 45: 11,
    }
    crest_cols = {30, 31, 34, 35, 38, 39, 42, 43}

    for vx, vy in ((29, 14), (32, 13), (33, 13), (36, 12), (37, 11), (40, 10), (41, 9)):
        pset(img, vx, vy, yellow[4] if vx % 2 == 0 else orange[5])
        pset(img, vx, vy - 1, orange[5] if vx % 2 == 0 else yellow[5])

    for x in range(29, 46):
        yt = scallop_top[x]
        yb = scallop_bot[x]
        if x == 45:
            vline(img, x, yt, yb, steel[0])
            continue
        pset(img, x, yt, steel[0])
        if yt + 1 < yb:
            pset(img, x, yt + 1, steel[6] if x in crest_cols else steel[4])
        for y in range(yt + 2, yb):
            rel = (y - yt) / max(1, (yb - yt))
            if rel < 0.48:
                c = steel[4] if x in crest_cols else steel[3]
            elif rel < 0.78:
                c = steel[2]
            else:
                c = steel[1]
            pset(img, x, y, c)
        if x in (33, 37, 41) and yt + 2 < yb:
            pset(img, x, yt + 2, steel[1])
            if yt + 3 < yb:
                pset(img, x, yt + 3, steel[1])
        pset(img, x, yb, steel[0])

    # 8. Near axle bracket connecting undercarriage frame to wheel hub
    for i in range(11):
        ax = 30 + i
        ay = 19 + (i * 5) // 10
        pset(img, ax, ay - 1, steel[0])
        pset(img, ax, ay, steel[4] if i < 7 else steel[3])
        pset(img, ax, ay + 1, steel[0])
    pset(img, 40, 24, steel[5])

    # 9. Near wooden handle (front-left, x=1..11, y=13..17)
    hline(img, 2, 10, 13, wood[0])
    pset(img, 1, 14, wood[0])
    hline(img, 2, 8, 14, wood[6])
    hline(img, 9, 10, 14, wood[4])
    pset(img, 1, 15, wood[0])
    hline(img, 2, 8, 15, wood[4])
    hline(img, 9, 11, 15, steel[3])
    pset(img, 1, 16, wood[0])
    hline(img, 2, 8, 16, wood[2])
    hline(img, 9, 11, 16, steel[1])
    hline(img, 2, 8, 17, wood[0])
    hline(img, 9, 11, 17, steel[0])

    # 10. Near rear iron foot (V-leg resting on ground at x=17..24, y=19..29)
    for dy in range(19, 29):
        t = (dy - 19) / 9.0
        lx = int(round(17.0 + 2.0 * t))
        rx = int(round(23.5 - 2.0 * t))
        pset(img, lx, dy, steel[0])
        pset(img, lx + 1, dy, steel[5] if dy < 25 else steel[4])
        if lx + 2 < rx:
            pset(img, lx + 2, dy, steel[1])
        pset(img, rx - 1, dy, steel[3] if dy < 24 else steel[2])
        pset(img, rx, dy, steel[0])
    hline(img, 18, 23, 28, steel[4])
    pset(img, 18, 28, steel[0])
    pset(img, 23, 28, steel[0])
    hline(img, 18, 23, 29, steel[0])

    return img


def draw_single_boss(img, cx, brim_cy, brim_rx, brim_ry, dome_rx, dome_h, rivets, plank_mask):
    steel = PAL["steel"]
    white = PAL["white"]
    wood = PAL["wood"]
    w, h = img.size

    # Subtle 1px drop shadow onto underlying plank or adjacent boss
    for y in range(int(brim_cy - brim_ry) - 1, int(brim_cy + brim_ry) + 3):
        for x in range(int(cx - brim_rx) - 1, int(cx + brim_rx) + 3):
            d = ((x - (cx + 0.9)) / (brim_rx + 0.4)) ** 2 + ((y - (brim_cy + 0.8)) / (brim_ry + 0.3)) ** 2
            if d <= 1.0 and 0 <= x < w and 0 <= y < h:
                cur = img.getpixel((x, y))
                if cur[3] == 255:
                    if (x, y) in plank_mask and cur not in (wood[0], steel[0]):
                        pset(img, x, y, wood[1] if y >= 11 else wood[2])
                    elif cur in (steel[3], steel[4], steel[5], steel[6]):
                        pset(img, x, y, steel[1])

    # 1. Flat riveted brim (3/4 ellipse)
    brim_pixels = set()
    for y in range(int(brim_cy - brim_ry) - 1, int(brim_cy + brim_ry) + 2):
        for x in range(int(cx - brim_rx) - 1, int(cx + brim_rx) + 2):
            d = ((x - cx) / brim_rx) ** 2 + ((y - brim_cy) / brim_ry) ** 2
            if d <= 1.0:
                brim_pixels.add((x, y))

    for (x, y) in brim_pixels:
        if is_mask_edge(brim_pixels, x, y):
            pset(img, x, y, steel[0])
        else:
            nx = (x - cx) / brim_rx
            ny = (y - brim_cy) / brim_ry
            g = nx * 0.65 + ny * 0.55
            if g < -0.25:
                pset(img, x, y, steel[5])
            elif g < 0.18:
                pset(img, x, y, steel[4])
            elif g < 0.52:
                pset(img, x, y, steel[3])
            else:
                pset(img, x, y, steel[2])

    # 2. Rivets around the flat brim
    for rx_r, ry_r in rivets:
        pset(img, rx_r, ry_r, steel[6])
        if (rx_r + 1, ry_r) in brim_pixels and img.getpixel((rx_r + 1, ry_r)) != steel[0]:
            pset(img, rx_r + 1, ry_r, steel[1])

    # 3. Bright steel half-dome rising above the flat brim
    dome_pixels = set()
    base_y = brim_cy - 0.15
    for x in range(int(math.floor(cx - dome_rx)) - 1, int(math.ceil(cx + dome_rx)) + 2):
        ux = (x - cx) / dome_rx
        if abs(ux) <= 1.0:
            span = math.sqrt(max(0.0, 1.0 - ux * ux))
            y_top = base_y - dome_h * span
            y_bot = base_y + 1.25 * span
            for y in range(int(math.ceil(y_top - 0.35)), int(math.floor(y_bot + 0.45)) + 1):
                dome_pixels.add((x, y))

    lx, ly, lz = -0.54, -0.64, 0.55
    for (x, y) in dome_pixels:
        up_out = (x, y - 1) not in dome_pixels
        left_out = (x - 1, y) not in dome_pixels
        right_out = (x + 1, y) not in dome_pixels
        down_out = (x, y + 1) not in dome_pixels

        if up_out or ((left_out or right_out) and y <= base_y):
            pset(img, x, y, steel[0])
        elif down_out:
            pset(img, x, y, steel[0] if x >= cx - 1 else steel[1])
        else:
            sx = (x - cx) / dome_rx
            sy = (y - (base_y + 0.3)) / dome_h
            r2 = sx * sx + sy * sy
            if r2 > 0.96:
                scale = math.sqrt(0.96 / r2)
                sx *= scale
                sy *= scale
                r2 = 0.96
            sz = math.sqrt(max(0.0, 1.0 - r2))
            dot = sx * lx + sy * ly + sz * lz

            if dot > 0.87:
                pset(img, x, y, white[6])
            elif dot > 0.72:
                pset(img, x, y, steel[6])
            elif dot > 0.48:
                pset(img, x, y, steel[5])
            elif dot > 0.20:
                pset(img, x, y, steel[4])
            elif dot > -0.06:
                pset(img, x, y, steel[3])
            else:
                pset(img, x, y, steel[2])


def draw_shield_boss_nest():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft contact shadow under plank (y=14)
    hline(img, 1, 30, 14, pave[0])
    hline(img, 3, 28, 14, ink[0])
    pset(img, 30, 13, pave[0])

    # 2. Wooden plank in strict 3/4 top-down view (top plane y=5..10, front face y=11..13)
    plank_mask = set()
    for y in range(5, 14):
        x0 = 2 if y <= 6 else 1
        x1 = 29 if y <= 6 else 30
        for x in range(x0, x1 + 1):
            plank_mask.add((x, y))

    for (x, y) in plank_mask:
        x0 = 2 if y <= 6 else 1
        x1 = 29 if y <= 6 else 30
        if y == 5 or y == 13 or x == x0 or x == x1:
            pset(img, x, y, wood[0])
        elif y <= 10:
            base = cedar[4] if x < 14 else cedar[3]
            if (y == 7 and x % 5 in (1, 2)) or (y == 9 and (x + 2) % 6 in (0, 1)):
                base = cedar[5] if x < 12 else cedar[2]
            if y == 6 and x % 7 == 3:
                base = cedar[2]
            pset(img, x, y, base)
        elif y == 11:
            pset(img, x, y, cedar[5] if x < 20 else cedar[4])
        else:
            c = wood[4] if (x < 16 and x % 4 != 0) else wood[3]
            if x in (6, 15, 24):
                c = wood[2]
            pset(img, x, y, c)

    pset(img, 2, 9, wood[1])
    pset(img, 29, 8, wood[1])

    # 3. Three overlapping broad steel shield bosses (back-left, back-right, front-center)
    draw_single_boss(
        img,
        cx=8.8,
        brim_cy=7.6,
        brim_rx=6.5,
        brim_ry=2.6,
        dome_rx=4.1,
        dome_h=6.1,
        rivets=[(4, 7), (5, 9), (8, 9), (6, 6), (12, 6)],
        plank_mask=plank_mask,
    )

    draw_single_boss(
        img,
        cx=22.2,
        brim_cy=7.6,
        brim_rx=6.5,
        brim_ry=2.6,
        dome_rx=4.1,
        dome_h=6.1,
        rivets=[(19, 6), (25, 6), (27, 8), (25, 9), (22, 9)],
        plank_mask=plank_mask,
    )

    draw_single_boss(
        img,
        cx=15.5,
        brim_cy=9.5,
        brim_rx=6.6,
        brim_ry=2.7,
        dome_rx=4.2,
        dome_h=6.0,
        rivets=[(10, 9), (12, 11), (15, 11), (19, 11), (21, 9)],
        plank_mask=plank_mask,
    )

    return img


def render_rod_segment(img, points, radius_fn, is_front):
    steel = PAL["steel"]
    white = PAL["white"]
    w, h = img.size

    best = {}
    for px, py, t_val in points:
        rad = radius_fn(t_val)
        x_min = max(0, int(math.floor(px - rad - 1)))
        x_max = min(w - 1, int(math.ceil(px + rad + 1)))
        y_min = max(0, int(math.floor(py - rad - 1)))
        y_max = min(h - 1, int(math.ceil(py + rad + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dist = math.hypot(x - px, y - py)
                if dist <= rad:
                    if (x, y) not in best or dist < best[(x, y)][0]:
                        best[(x, y)] = (dist, x - px, y - py, rad)

    seg_mask = set(best.keys())
    for (x, y), (dist, dx, dy, rad) in best.items():
        if is_mask_edge(seg_mask, x, y):
            pset(img, x, y, steel[0])
        else:
            ny = dy / max(0.5, rad)
            nx = dx / max(0.5, rad)
            light = -0.35 * nx - 0.85 * ny
            if is_front:
                if light > 0.32 and 11 <= x <= 16:
                    pset(img, x, y, white[5] if x == 13 else steel[6])
                elif light > 0.16:
                    pset(img, x, y, steel[5])
                elif light > -0.18:
                    pset(img, x, y, steel[4])
                else:
                    pset(img, x, y, steel[2])
            else:
                if light > 0.18:
                    pset(img, x, y, steel[3])
                elif light > -0.20:
                    pset(img, x, y, steel[2])
                else:
                    pset(img, x, y, steel[1])


def rad_back(tv):
    return 1.45


def rad_tip(tv):
    u = (tv - 2.75) / 0.35
    if u < 0.0:
        u = 0.0
    elif u > 1.0:
        u = 1.0
    return max(0.65, 1.55 - 0.95 * u)


def rad_front_upper(tv):
    return 1.72


def rad_front_lower(tv):
    return 1.68


def draw_giant_corkscrew():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    steel = PAL["steel"]
    red = PAL["red"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under square scrap block (y=45..46)
    hline(img, 4, 27, 45, pave[0])
    hline(img, 6, 25, 45, ink[0])
    hline(img, 5, 26, 46, pave[0])
    vline(img, 27, 42, 44, pave[0])
    pset(img, 27, 44, ink[0])

    # 2. Square scrap block in 3/4 top-down view (top face y=33..38, front face y=39..45)
    for y in range(33, 39):
        t = (y - 33) / 5.0
        x0 = int(round(7.0 - 2.0 * t))
        x1 = int(round(24.0 + 2.0 * t))
        for x in range(x0, x1 + 1):
            if y == 33 or x == x0 or x == x1:
                pset(img, x, y, wood[0])
            else:
                c = cedar[5] if (x + y < 52) else cedar[4]
                if x > 20:
                    c = cedar[3]
                if y == 35 and x in (8, 9, 10, 21, 22):
                    c = cedar[3]
                if y == 37 and x in (7, 8, 9):
                    c = cedar[6]
                pset(img, x, y, c)

    for sx, sy in ((16, 36), (17, 36), (18, 36), (17, 37), (18, 37), (19, 37), (20, 37), (21, 38), (22, 38)):
        pset(img, sx, sy, cedar[2])

    for x in range(6, 26):
        if x not in (21, 22):
            pset(img, x, 38, cedar[5] if x < 18 else cedar[4])
    pset(img, 5, 38, wood[0])
    pset(img, 26, 38, wood[0])

    for y in range(39, 46):
        for x in range(5, 27):
            if y == 45 or x == 5 or x == 26:
                pset(img, x, y, wood[0])
            else:
                if x < 14:
                    c = cedar[2] if (y % 2 == 0 or x % 5 != 0) else wood[4]
                elif x < 21:
                    c = wood[4] if y < 43 else wood[3]
                else:
                    c = wood[3] if y < 42 else wood[2]
                if (y == 41 and 7 <= x <= 12) or (y == 43 and 14 <= x <= 19):
                    c = wood[2]
                if x == 11 and 39 <= y <= 41:
                    c = wood[1]
                pset(img, x, y, c)

    for py in range(41, 45):
        for px in range(21, 26):
            if py in (41, 44) or px in (21, 25):
                pset(img, px, py, steel[0])
            else:
                pset(img, px, py, steel[2])
    pset(img, 22, 42, steel[4])
    pset(img, 24, 43, steel[4])

    # Dark puncture hole in center of top face where corkscrew tip enters
    for hx in range(14, 18):
        pset(img, hx, 35, wood[1])
        pset(img, hx, 36, wood[0])
    pset(img, 13, 35, cedar[6])
    pset(img, 18, 36, cedar[5])

    # 3. Giant iron corkscrew: 3 thick turns with clear daylight between turns
    def helix_pt(t):
        if t <= 2.75:
            rad = 6.2 if t <= 2.0 else 6.2 - 0.8 * ((t - 2.0) / 0.75)
            ang = 2.0 * math.pi * t
            cx = 15.5 - rad * math.sin(ang)
            cy = 7.6 + 8.2 * t + 1.15 * (1.0 - math.cos(ang))
            return cx, cy
        else:
            x_s, y_s = helix_pt(2.75)
            u = (t - 2.75) / 0.35
            if u < 0.0:
                u = 0.0
            elif u > 1.0:
                u = 1.0
            rem = 1.0 - u
            blend = 1.0 - (rem * math.sqrt(rem))
            cx = x_s + (15.5 - x_s) * blend
            cy = y_s + (36.0 - y_s) * u
            return cx, cy

    def sample_curve(t0, t1, steps=90):
        pts = []
        for i in range(steps + 1):
            tv = t0 + (t1 - t0) * (i / steps)
            px, py = helix_pt(tv)
            pts.append((px, py, tv))
        return pts

    render_rod_segment(img, sample_curve(0.73, 1.27), rad_back, is_front=False)
    render_rod_segment(img, sample_curve(1.73, 2.27), rad_back, is_front=False)
    render_rod_segment(img, sample_curve(2.73, 3.10), rad_tip, is_front=True)
    pset(img, 15, 36, steel[3])
    pset(img, 16, 36, steel[0])

    for y in range(8, 10):
        pset(img, 14, y, steel[0])
        pset(img, 15, y, steel[5])
        pset(img, 16, y, steel[3])
        pset(img, 17, y, steel[0])

    render_rod_segment(img, sample_curve(0.02, 0.77), rad_front_upper, is_front=True)
    render_rod_segment(img, sample_curve(1.23, 1.77), rad_front_upper, is_front=True)
    render_rod_segment(img, sample_curve(2.23, 2.77), rad_front_lower, is_front=True)

    # 4. Red wooden crossgrip across the top (x=3..28, y=2..8) in 3/4 top-down view
    for x in range(3, 29):
        is_knob = (x <= 6) or (x >= 25)
        y_top = 2
        y_bot = 8 if is_knob or (12 <= x <= 19) else 7

        if x == 3 or x == 28:
            vline(img, x, 3, 7, red[0])
            continue

        pset(img, x, y_top, red[0])
        if x in (4, 5):
            pset(img, x, 3, red[4])
            pset(img, x, 4, red[5] if x == 4 else red[3])
            pset(img, x, 5, red[3])
            pset(img, x, 6, red[2])
            pset(img, x, 7, red[1] if y_bot == 8 else red[0])
            if y_bot == 8:
                pset(img, x, 8, red[0])
            if x == 5:
                pset(img, 5, 4, red[2])
                pset(img, 5, 5, red[1])
        else:
            pset(img, x, 3, red[5] if (x < 21 and x % 4 != 0) else red[4])
            pset(img, x, 4, red[4] if x < 22 else red[3])
            pset(img, x, 5, red[3] if x < 23 else red[2])
            pset(img, x, 6, red[2] if y_bot == 8 else red[1])
            if y_bot == 8:
                pset(img, x, 7, red[1])
            pset(img, x, y_bot, red[0])

    # Central forged iron T-collar and top peened rivet boss (x=13..18, y=1..8)
    hline(img, 14, 17, 1, steel[0])
    for y in range(2, 9):
        pset(img, 13, y, steel[0])
        pset(img, 18, y, steel[0])
    hline(img, 14, 17, 2, steel[6])
    pset(img, 17, 2, steel[4])
    for x in range(14, 18):
        c_top = steel[5] if x <= 15 else steel[4]
        c_mid = steel[4] if x <= 15 else steel[3]
        c_low = steel[2] if x <= 15 else steel[1]
        pset(img, x, 3, c_top)
        pset(img, x, 4, c_top)
        pset(img, x, 5, c_mid)
        pset(img, x, 6, c_low)
        pset(img, x, 7, steel[1])
        pset(img, x, 8, steel[0])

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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ember-wheelbarrow", (48, 32), draw_ember_wheelbarrow()),
        ("fa-shield-boss-nest", (32, 16), draw_shield_boss_nest()),
        ("fa-giant-corkscrew", (32, 48), draw_giant_corkscrew()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        save_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()