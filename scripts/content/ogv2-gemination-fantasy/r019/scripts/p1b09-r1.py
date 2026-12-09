import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)


def vline(img, x, y0, y1, color):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height, y1 + 1)):
            img.putpixel((x, y), color)


def ellipse_fill(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def draw_sea_boots():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tar = PAL["kuro"]
    ocher = PAL["floorwood"]
    yel = PAL["yellow"]
    sole = PAL["darkwood"]
    shad = PAL["asphalt"]

    # Contact shadow beneath boots
    ellipse_fill(img, 10, 27, 8, 2.6, shad[0])
    ellipse_fill(img, 22, 28, 8, 2.6, shad[0])
    hline(img, 4, 28, 29, shad[0])
    hline(img, 6, 26, 30, shad[1])

    # Left boot sole (broad toe pointing down-left)
    for y, (x0, x1) in [
        (25, (2, 15)),
        (26, (2, 15)),
        (27, (3, 14)),
        (28, (4, 11)),
    ]:
        hline(img, x0, x1, y, sole[0])
    hline(img, 3, 13, 26, sole[2])
    hline(img, 4, 10, 27, sole[1])

    # Left boot foot vamp
    foot_rows_l = [
        (19, 7, 15),
        (20, 5, 15),
        (21, 3, 15),
        (22, 2, 15),
        (23, 2, 15),
        (24, 2, 15),
        (25, 3, 14),
        (26, 4, 11),
    ]
    for y, x0, x1 in foot_rows_l:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 26:
                c = tar[0]
            elif y <= 21 and x <= 9:
                c = tar[3]
            elif y == 22 and x <= 8:
                c = tar[4]
            elif x <= 7 and y <= 24:
                c = tar[2]
            elif x >= 13:
                c = tar[1]
            else:
                c = tar[1] if y >= 24 else tar[2]
            put(img, x, y, c)
    put(img, 5, 21, tar[5])
    put(img, 6, 21, tar[4])
    put(img, 4, 22, tar[4])

    # Left boot shaft
    for y in range(13, 20):
        for x in range(7, 16):
            if x == 7 or x == 15 or y == 13:
                c = tar[0]
            elif x in (8, 9):
                c = tar[3] if y >= 15 else tar[2]
            elif x in (10, 11):
                c = tar[2]
            elif x in (12, 13):
                c = tar[1]
            else:
                c = tar[0]
            put(img, x, y, c)
    put(img, 9, 18, tar[1])
    put(img, 10, 18, tar[1])
    put(img, 11, 18, tar[0])
    put(img, 9, 19, tar[3])

    # Wide folded ocher cuff on left boot
    cuff_l = [
        (4, 7, 14),
        (5, 6, 15),
        (6, 5, 16),
        (7, 5, 16),
        (8, 5, 16),
        (9, 5, 16),
        (10, 5, 16),
        (11, 5, 16),
        (12, 6, 16),
        (13, 7, 15),
    ]
    for y, x0, x1 in cuff_l:
        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or y == 4 or y == 13 or (y == 12 and x in (6, 16)))
            if is_edge:
                c = ocher[0]
            elif y <= 7:
                c = yel[4] if x <= 11 else ocher[4]
            elif y == 8:
                c = yel[4] if x <= 10 else (ocher[4] if x <= 13 else ocher[3])
            elif x <= 8:
                c = ocher[4]
            elif x <= 12:
                c = ocher[3] if y <= 10 else ocher[2]
            elif x <= 14:
                c = ocher[2]
            else:
                c = ocher[1]
            put(img, x, y, c)

    vline(img, 6, 7, 11, yel[4])
    put(img, 7, 8, yel[5])
    put(img, 11, 12, ocher[1])
    put(img, 12, 11, ocher[2])

    # Dark interior hollow at top of left boot
    for y, x0, x1 in [(5, 8, 13), (6, 7, 14), (7, 8, 13)]:
        for x in range(x0, x1 + 1):
            if y == 5:
                put(img, x, y, ocher[1] if x >= 11 else ocher[0])
            elif y == 6:
                put(img, x, y, tar[0] if 8 <= x <= 13 else ocher[1])
            else:
                put(img, x, y, tar[0] if 9 <= x <= 12 else tar[1])
    hline(img, 7, 12, 8, yel[4])
    put(img, 13, 8, ocher[4])

    # Right boot sole (broad toe pointing down-right)
    for y, (x0, x1) in [
        (26, (16, 29)),
        (27, (16, 30)),
        (28, (17, 29)),
        (29, (20, 28)),
    ]:
        hline(img, x0, x1, y, sole[0])
    hline(img, 17, 28, 27, sole[2])
    hline(img, 20, 27, 28, sole[1])

    # Right boot foot vamp
    foot_rows_r = [
        (20, 16, 24),
        (21, 16, 26),
        (22, 16, 28),
        (23, 16, 29),
        (24, 16, 30),
        (25, 16, 30),
        (26, 17, 29),
        (27, 20, 28),
    ]
    for y, x0, x1 in foot_rows_r:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 27:
                c = tar[0]
            elif y <= 22 and 18 <= x <= 26:
                c = tar[3]
            elif y == 23 and 21 <= x <= 27:
                c = tar[3] if x <= 25 else tar[2]
            elif x <= 18:
                c = tar[2] if y <= 23 else tar[1]
            elif x >= 27:
                c = tar[1]
            else:
                c = tar[2] if y <= 24 else tar[1]
            put(img, x, y, c)
    put(img, 22, 22, tar[5])
    put(img, 23, 22, tar[4])
    put(img, 24, 22, tar[4])
    put(img, 23, 23, tar[4])
    put(img, 25, 23, tar[3])

    # Right boot shaft
    for y in range(14, 21):
        for x in range(16, 25):
            if x == 16 or x == 24 or y == 14:
                c = tar[0]
            elif x in (17, 18):
                c = tar[3] if y >= 16 else tar[2]
            elif x in (19, 20, 21):
                c = tar[2]
            elif x == 22:
                c = tar[1]
            else:
                c = tar[0]
            put(img, x, y, c)
    put(img, 19, 19, tar[1])
    put(img, 20, 19, tar[1])
    put(img, 21, 19, tar[0])
    put(img, 18, 20, tar[4])

    # Wide folded ocher cuff on right boot
    cuff_r = [
        (5, 17, 24),
        (6, 16, 25),
        (7, 15, 26),
        (8, 15, 26),
        (9, 15, 26),
        (10, 15, 26),
        (11, 15, 26),
        (12, 15, 26),
        (13, 16, 26),
        (14, 17, 25),
    ]
    for y, x0, x1 in cuff_r:
        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or y == 5 or y == 14 or (y == 13 and x in (16, 26)))
            if is_edge:
                c = ocher[0]
            elif y <= 8:
                c = yel[4] if x <= 21 else ocher[4]
            elif y == 9:
                c = yel[4] if x <= 20 else (ocher[4] if x <= 23 else ocher[3])
            elif x <= 18:
                c = ocher[4]
            elif x <= 22:
                c = ocher[3] if y <= 11 else ocher[2]
            elif x <= 24:
                c = ocher[2]
            else:
                c = ocher[1]
            put(img, x, y, c)

    vline(img, 16, 8, 12, yel[4])
    put(img, 17, 9, yel[5])
    put(img, 23, 13, ocher[1])
    put(img, 23, 14, tar[0])

    # Dark interior hollow at top of right boot
    for y, x0, x1 in [(6, 18, 23), (7, 17, 24), (8, 18, 23)]:
        for x in range(x0, x1 + 1):
            if y == 6:
                put(img, x, y, ocher[1] if x >= 21 else ocher[0])
            elif y == 7:
                put(img, x, y, tar[0] if 18 <= x <= 23 else ocher[1])
            else:
                put(img, x, y, tar[0] if 19 <= x <= 22 else tar[1])
    hline(img, 17, 22, 9, yel[4])
    put(img, 23, 9, ocher[4])

    return img


def draw_signal_horn():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brass = PAL["yellow"]
    copper = PAL["floorwood"]
    oak = PAL["wood"]
    iron = PAL["steel"]
    dark = PAL["kuro"]
    shad = PAL["asphalt"]

    # Contact shadow under oak cradle feet
    ellipse_fill(img, 16, 28, 12, 2.5, shad[0])
    hline(img, 5, 26, 29, shad[0])
    hline(img, 7, 24, 30, shad[1])

    # Crossbeam connecting the two oak cradle supports
    for y in range(21, 26):
        for x in range(8, 23):
            if y == 21 or y == 25 or x == 8 or x == 22:
                c = oak[0]
            elif y == 22:
                c = oak[5] if x <= 16 else oak[4]
            elif y == 23:
                c = oak[4] if x <= 15 else oak[3]
            else:
                c = oak[2]
            put(img, x, y, c)

    # Rear-left splayed foot
    left_foot = [
        (24, 6, 12),
        (25, 5, 13),
        (26, 4, 13),
        (27, 4, 13),
        (28, 4, 8),
    ]
    for y, x0, x1 in left_foot:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28 or (y == 27 and x >= 9):
                c = oak[0]
            elif y == 24 or (y == 25 and x <= 7):
                c = oak[5]
            elif y == 25:
                c = oak[4]
            elif x <= 8:
                c = oak[3] if y == 26 else oak[2]
            else:
                c = oak[2]
            put(img, x, y, c)

    # Rear-left upright yoke
    for y in range(16, 25):
        for x in range(7, 12):
            if x == 7 or x == 11 or y == 16:
                c = oak[0]
            elif x == 8:
                c = oak[5] if y <= 20 else oak[4]
            elif x == 9:
                c = oak[4]
            else:
                c = oak[2]
            put(img, x, y, c)

    # Front-right splayed foot (left toe and arch)
    splay_front = [
        (24, 15, 24),
        (25, 13, 26),
        (26, 12, 27),
        (27, 11, 28),
        (28, 11, 17),
        (29, 12, 16),
    ]
    for y, x0, x1 in splay_front:
        for x in range(x0, x1 + 1):
            if y == 27 and 18 <= x <= 20:
                put(img, x, y, oak[0])
                continue
            if x == x0 or x == x1 or y == 29 or (y == 28 and x in (11, 17)):
                c = oak[0]
            elif y == 24:
                c = oak[5]
            elif y == 25 and (x <= 16 or x >= 23):
                c = oak[5] if x <= 16 else oak[4]
            elif y == 26 and x <= 15:
                c = oak[5]
            elif x <= 17:
                c = oak[4] if y <= 27 else oak[3]
            elif x <= 23:
                c = oak[3]
            else:
                c = oak[2]
            put(img, x, y, c)

    # Right toe of front splayed foot
    for y, x0, x1 in [(27, 21, 28), (28, 22, 28), (29, 23, 27)]:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29 or (y == 28 and x == 28):
                c = oak[0]
            elif y == 27 and x >= 25:
                c = oak[4]
            elif y == 27:
                c = oak[3]
            else:
                c = oak[2]
            put(img, x, y, c)

    # Front oak U-cradle block under horn body
    for y in range(18, 25):
        for x in range(16, 24):
            if x == 16 or x == 23 or y == 24:
                c = oak[0]
            elif x in (17, 18):
                c = oak[5] if y <= 20 else oak[4]
            elif x in (19, 20):
                c = oak[4] if y <= 21 else oak[3]
            else:
                c = oak[2]
            put(img, x, y, c)

    # Brass mouthpiece at lower-left rear
    mouth_pts = [
        (15, 3, 5),
        (16, 2, 6),
        (17, 2, 7),
        (18, 3, 7),
        (19, 4, 7),
    ]
    for y, x0, x1 in mouth_pts:
        for x in range(x0, x1 + 1):
            if x == x0 or y == 15 or y == 19:
                c = brass[0]
            elif y == 16:
                c = brass[5]
            elif y == 17:
                c = brass[4]
            else:
                c = brass[2]
            put(img, x, y, c)

    # Conical brass tube tilting upward to top-right
    for x in range(6, 22):
        t = (x - 6) / 15.0
        cy = 17.2 - t * 5.2
        half_h = 1.6 + (t ** 1.45) * 6.2
        y_top = int(round(cy - half_h))
        y_bot = int(round(cy + half_h))
        for y in range(y_top, y_bot + 1):
            rel = (y - y_top) / max(1, (y_bot - y_top))
            if y == y_top or y == y_bot:
                c = brass[0]
            elif rel < 0.22:
                c = brass[4]
            elif rel < 0.42:
                c = brass[5]
            elif rel < 0.65:
                c = brass[3]
            elif rel < 0.84:
                c = brass[2]
            else:
                c = copper[1]
            put(img, x, y, c)

    # Iron mounting straps clamping horn to cradle
    for y in range(15, 20):
        c = iron[0] if y in (15, 19) else (iron[5] if y == 16 else (iron[3] if y == 17 else iron[1]))
        put(img, 8, y, c)
        put(img, 9, y, iron[0] if y in (15, 19) else iron[2])
    for y in range(9, 19):
        if y in (9, 18):
            c1, c2 = iron[0], iron[0]
        elif y in (10, 11):
            c1, c2 = iron[5], iron[4]
        elif y <= 14:
            c1, c2 = iron[4], iron[3]
        elif y <= 16:
            c1, c2 = iron[2], iron[1]
        else:
            c1, c2 = iron[1], iron[0]
        put(img, 15, y, c1)
        put(img, 16, y, c2)

    # Mid-cone brass ferrule ring
    for y in range(12, 19):
        put(img, 12, y, brass[0] if y in (12, 18) else (brass[5] if y <= 14 else brass[3]))

    # Broad rolled brass bell framing dark oval interior
    cx, cy = 22.5, 11.5
    angle = -0.35
    ca, sa = math.cos(angle), math.sin(angle)
    rx_out, ry_out = 6.6, 8.8
    rx_rim, ry_rim = 4.5, 6.5

    bell_pixels = []
    for y in range(2, 22):
        for x in range(15, 31):
            dx = x - cx
            dy = y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            d_out = (u / rx_out) ** 2 + (v / ry_out) ** 2
            if d_out <= 1.0:
                bell_pixels.append((x, y, u, v, d_out))

    bell_coords = {(x, y) for (x, y, _, _, _) in bell_pixels}
    for (x, y, u, v, d_out) in bell_pixels:
        is_border = any((nx, ny) not in bell_coords for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        d_in = ((u - 0.3) / rx_rim) ** 2 + ((v + 0.1) / ry_rim) ** 2

        if is_border:
            c = brass[0]
        elif d_in > 1.0:
            light = (-u / rx_out) * 0.6 + (-v / ry_out) * 0.8
            if d_in < 1.24:
                c = brass[2] if light > -0.1 else copper[1]
            elif light > 0.35:
                c = brass[5]
            elif light > 0.0:
                c = brass[4]
            elif light > -0.35:
                c = brass[3]
            else:
                c = brass[2]
        else:
            throat_d = ((u + 1.1) / (rx_rim * 0.72)) ** 2 + ((v - 0.8) / (ry_rim * 0.72)) ** 2
            if throat_d < 0.45:
                c = dark[0]
            elif throat_d < 0.95:
                c = dark[1]
            elif v > 1.5 or u > 1.2:
                c = brass[0]
            else:
                c = dark[0]
        put(img, x, y, c)

    for px, py in [(18, 5), (19, 4), (20, 4), (21, 4), (17, 6), (17, 7)]:
        if (px, py) in bell_coords:
            put(img, px, py, brass[5])

    put(img, 22, 20, oak[0])
    put(img, 21, 21, oak[4])
    put(img, 22, 21, oak[3])

    return img


def draw_drying_oilskins():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    mustard = PAL["yellow"]
    ocher = PAL["floorwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    lining = PAL["straw"]
    brass = PAL["orange"]
    shad = PAL["asphalt"]

    # Contact shadow under broad wooden foot
    ellipse_fill(img, 16, 44, 12, 2.8, shad[0])
    hline(img, 5, 26, 45, shad[0])
    hline(img, 8, 23, 46, shad[1])

    # Broad wooden foot base
    foot_shape = [
        (39, 9, 22),
        (40, 6, 25),
        (41, 5, 26),
        (42, 5, 26),
        (43, 5, 26),
        (44, 6, 25),
    ]
    for y, x0, x1 in foot_shape:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 39 or y == 44:
                c = wood[0]
            elif y == 40:
                c = cedar[5] if x <= 18 else wood[6]
            elif y == 41:
                c = wood[6] if x <= 17 else wood[5]
            elif y == 42:
                c = wood[4] if x <= 16 else wood[3]
            else:
                c = wood[3] if x <= 15 else wood[2]
            put(img, x, y, c)

    # Forward cross-foot stabilizer
    for y in range(41, 47):
        for x in range(12, 20):
            if x == 12 or x == 19 or y == 46:
                c = wood[0]
            elif y in (41, 42):
                c = cedar[5] if x <= 16 else wood[6]
            elif y == 43:
                c = wood[5] if x <= 16 else wood[4]
            elif y == 44:
                c = wood[3]
            else:
                c = wood[2]
            put(img, x, y, c)

    # Diagonal wooden braces flanking upright post
    for dx in range(1, 5):
        put(img, 13 - dx, 37 + dx, wood[0])
        put(img, 14 - dx, 37 + dx, wood[5])
        put(img, 18 + dx, 37 + dx, wood[0])
        put(img, 17 + dx, 37 + dx, wood[3])

    # Central vertical wooden post visible between split hem panels
    for y in range(28, 43):
        for x in range(13, 19):
            if x == 13 or x == 18:
                c = wood[0]
            elif x == 14:
                c = wood[6] if y >= 35 else wood[4]
            elif x == 15:
                c = wood[5] if y >= 34 else wood[3]
            elif x == 16:
                c = wood[4] if y >= 35 else wood[2]
            else:
                c = wood[2] if y >= 35 else wood[1]
            put(img, x, y, c)
    put(img, 15, 40, wood[2])
    put(img, 16, 40, wood[1])

    # T-rack top rail ends extending past coat shoulders
    for x0, x1 in [(2, 6), (25, 29)]:
        for y in range(9, 14):
            for x in range(x0, x1 + 1):
                if y == 9 or y == 13 or x in (2, 29):
                    c = wood[0]
                elif y == 10:
                    c = cedar[5] if x < 16 else wood[5]
                elif y == 11:
                    c = wood[5] if x < 16 else wood[4]
                else:
                    c = wood[3] if x < 16 else wood[2]
                put(img, x, y, c)

    # Inner canvas lining glimpsed along split hem
    for y in range(28, 35):
        put(img, 13, y, lining[1])
        put(img, 18, y, lining[0])

    # Mustard-yellow oilskin coat torso and split lower hem
    for y in range(8, 40):
        flare = (y - 8) // 9
        lx = 8 - min(2, flare)
        rx = 23 + min(2, flare)

        split_active = y >= 28
        if y == 28:
            gap_l, gap_r = 15, 16
        elif y in (29, 30):
            gap_l, gap_r = 14, 17
        elif y in (31, 32, 33, 34, 35, 36):
            gap_l, gap_r = 13, 18
        else:
            gap_l, gap_r = 12, 19

        for x in range(lx, rx + 1):
            if split_active and gap_l < x < gap_r:
                continue

            if y == 39 and (x <= lx + 1 or x >= rx - 1 or x in (gap_l, gap_r)):
                continue

            is_outer = (
                x == lx
                or x == rx
                or (split_active and x in (gap_l, gap_r))
                or (y == 39)
                or (y == 38 and (x <= lx + 1 or x >= rx - 1 or x in (gap_l, gap_r)))
            )

            if is_outer:
                c = mustard[0]
            elif y <= 12:
                c = mustard[5] if x <= 16 else mustard[4]
            else:
                if x <= lx + 2:
                    c = mustard[4]
                elif x in (9, 10):
                    c = mustard[5] if y <= 24 else mustard[4]
                elif x == 11:
                    c = mustard[3]
                elif x == 12:
                    c = mustard[2]
                elif x in (13, 14):
                    c = mustard[4] if y <= 26 else mustard[3]
                elif x == 15:
                    c = mustard[3]
                elif x == 16:
                    c = ocher[2]
                elif x in (17, 18):
                    c = mustard[3]
                elif x == 19:
                    c = mustard[2]
                elif x in (20, 21):
                    c = mustard[3] if y <= 25 else mustard[2]
                else:
                    c = mustard[1]
            put(img, x, y, c)

    # Storm placket brass clasps
    for ty in (15, 19, 23, 26):
        put(img, 14, ty, brass[4])
        put(img, 15, ty, brass[3])
        put(img, 16, ty, mustard[0])

    # Left hanging sleeve
    for y in range(10, 32):
        x0 = 4 if y <= 14 else 3
        x1 = 8 if y <= 24 else 7
        if y == 10:
            x0, x1 = 5, 8
        if y == 31:
            x0, x1 = 4, 6
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 10 or y == 31 or (y == 30 and x in (3, 7)):
                c = mustard[0]
            elif y <= 13:
                c = mustard[5]
            elif x == x0 + 1:
                c = mustard[5] if y <= 21 else mustard[4]
            elif x == x0 + 2:
                c = mustard[4] if y <= 25 else mustard[3]
            else:
                c = mustard[2]
            put(img, x, y, c)
    put(img, 4, 30, ocher[1])
    put(img, 5, 30, mustard[1])

    # Right hanging sleeve
    for y in range(10, 32):
        x0 = 23 if y <= 24 else 24
        x1 = 27 if y <= 14 else 28
        if y == 10:
            x0, x1 = 23, 26
        if y == 31:
            x0, x1 = 25, 27
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 10 or y == 31 or (y == 30 and x in (24, 28)):
                c = mustard[0]
            elif y <= 13:
                c = mustard[4]
            elif x == x0 + 1:
                c = mustard[3]
            elif x == x0 + 2:
                c = mustard[2]
            else:
                c = mustard[1]
            put(img, x, y, c)
    put(img, 26, 30, ocher[1])

    # Hood folded across top rail
    hood_rows = [
        (2, 11, 20),
        (3, 9, 22),
        (4, 8, 23),
        (5, 7, 24),
        (6, 7, 24),
        (7, 7, 24),
        (8, 8, 24),
        (9, 8, 23),
        (10, 9, 22),
        (11, 11, 20),
    ]
    for y, x0, x1 in hood_rows:
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 2
                or y == 11
                or (y == 3 and x in (9, 10, 21, 22))
                or (y == 10 and x in (9, 10, 21, 22))
            )
            if is_border:
                c = mustard[0]
            elif y in (3, 4, 5):
                c = mustard[5] if x <= 17 else mustard[4]
            elif y in (6, 7):
                c = mustard[4] if x <= 15 else mustard[3]
            elif y == 8:
                c = mustard[3] if x <= 16 else mustard[2]
            else:
                c = ocher[3] if x <= 16 else ocher[2]
            put(img, x, y, c)

    # Diagonal hood fold crease
    for fx, fy in [(10, 7), (11, 7), (12, 6), (13, 6), (14, 6), (15, 7), (16, 7)]:
        put(img, fx, fy, ocher[3])
        put(img, fx, fy - 1, mustard[5])

    # Rolled hood brim hollow facing right-front
    for y, x0, x1 in [(5, 19, 22), (6, 18, 23), (7, 18, 23), (8, 19, 22), (9, 20, 22)]:
        for x in range(x0, x1 + 1):
            if x == x0 or y == 5:
                put(img, x, y, mustard[4])
            elif x == 23:
                put(img, x, y, mustard[0])
            elif x == 22 or y == 8:
                put(img, x, y, lining[2])
            else:
                put(img, x, y, ocher[0])

    hline(img, 10, 21, 11, mustard[0])
    hline(img, 11, 19, 12, ocher[2])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x},{y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")
    out_dir = Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-pirate-sea-boots", (32, 32), draw_sea_boots()),
        ("fa-pirate-signal-horn", (32, 32), draw_signal_horn()),
        ("fa-pirate-drying-oilskins", (32, 48), draw_drying_oilskins()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()