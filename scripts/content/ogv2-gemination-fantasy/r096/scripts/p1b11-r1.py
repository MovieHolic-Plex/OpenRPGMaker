import math
import os
import pathlib
import random
import sys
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(r, g, b) for shades in P.values() for (r, g, b, _) in shades}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def draw_washstand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = P["cedar"]
    bag = P["cha"]
    strap = P["darkwood"]
    brass = P["yellow"]
    rim = P["blue"]
    bowl = P["cream"]
    sh0 = P["ink"][0]
    sh1 = P["pavement"][0]

    # 1. Soft opaque contact shadow under square oak legs and lower shelf
    hline(img, 5, 26, 30, sh1)
    hline(img, 3, 28, 29, sh1)
    hline(img, 4, 27, 29, sh0)
    hline(img, 3, 8, 28, sh0)
    hline(img, 23, 28, 28, sh0)
    hline(img, 8, 23, 28, sh1)

    # 2. Recessed lower interior & lower slatted oak shelf between stand legs
    rect(img, 7, 22, 24, 27, strap[0])
    hline(img, 7, 24, 25, oak[0])
    for x in range(7, 25):
        c = oak[3] if x < 14 else (oak[2] if x < 20 else oak[1])
        if x in (11, 16, 20):
            c = oak[1]
        put(img, x, 26, c)
    hline(img, 7, 24, 27, oak[0])

    # 3. Square oak front legs (left x=3..6, right x=25..28, y=13..29)
    rect(img, 3, 13, 6, 29, oak[0])
    vline(img, 4, 14, 28, oak[5])
    vline(img, 5, 14, 28, oak[3])
    put(img, 4, 28, oak[3])
    put(img, 5, 28, oak[2])
    put(img, 4, 18, oak[4])
    put(img, 5, 22, oak[2])

    rect(img, 25, 13, 28, 29, oak[0])
    vline(img, 26, 14, 28, oak[3])
    vline(img, 27, 14, 28, oak[2])
    put(img, 26, 28, oak[2])
    put(img, 27, 28, oak[1])
    put(img, 27, 19, oak[1])
    put(img, 26, 24, oak[2])

    # 4. 3/4 Top plane of square oak stand (y=4..13, x=3..28)
    for y in range(4, 14):
        xL = 4 if y < 6 else 3
        xR = 27 if y < 6 else 28
        for x in range(xL, xR + 1):
            if y == 4 or y == 13 or x == xL or x == xR:
                put(img, x, y, oak[0])
            else:
                if x + y < 20:
                    c = oak[5]
                elif x + y < 28:
                    c = oak[4]
                else:
                    c = oak[3]
                if y == 8:
                    c = oak[3] if x < 16 else oak[2]
                put(img, x, y, c)

    hline(img, 5, 16, 5, oak[6])
    vline(img, 4, 6, 11, oak[6])

    # Four square corner post caps on top deck
    rect(img, 4, 4, 6, 6, oak[0])
    put(img, 5, 5, oak[6])
    rect(img, 25, 4, 27, 6, oak[0])
    put(img, 26, 5, oak[4])
    rect(img, 3, 11, 6, 13, oak[0])
    rect(img, 4, 12, 5, 12, oak[6])
    rect(img, 25, 11, 28, 13, oak[0])
    rect(img, 26, 12, 27, 12, oak[3])

    # Front oak apron rail directly below top plane
    hline(img, 6, 15, 14, oak[4])
    hline(img, 16, 25, 14, oak[3])
    hline(img, 6, 25, 15, oak[2])
    hline(img, 6, 25, 16, oak[0])

    # 5. Cream Enamel Basin with Rolled Blue Enamel Rim (nested in oak stand top)
    cx, cy = 15.5, 7.6
    rx_out, ry_out = 9.8, 5.7
    rx_in, ry_in = 7.6, 3.8

    # Lower cream enamel exterior curve peeking just beneath front blue rim
    for x in range(10, 22):
        put(img, x, 13, bowl[3] if x < 16 else bowl[2])
        put(img, x, 14, bowl[0])

    for y in range(2, 14):
        for x in range(5, 27):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d_out = dx * dx + dy * dy
            if d_out <= 1.0:
                dx_i = (x - cx) / rx_in
                dy_i = (y - (cy - 0.15)) / ry_in
                d_in = dx_i * dx_i + dy_i * dy_i

                if d_out >= 0.81:
                    put(img, x, y, rim[0])
                elif d_in > 1.0:
                    angle_light = (x - cx) * 0.7 + (y - cy) * 0.9
                    if y <= 4 and x < 15:
                        c = rim[5] if (x in (10, 11, 12) and y == 3) else rim[4]
                    elif y >= 11 and 9 <= x <= 14:
                        c = rim[4] if y == 11 else rim[3]
                    elif angle_light < -2.0:
                        c = rim[4]
                    elif angle_light < 2.5:
                        c = rim[3]
                    elif angle_light < 6.0:
                        c = rim[2]
                    else:
                        c = rim[1]
                    put(img, x, y, c)
                elif d_in >= 0.80:
                    put(img, x, y, rim[1] if (x < cx and y < cy) else bowl[1])
                else:
                    nx = (x - cx) / rx_in
                    ny = (y - cy) / ry_in
                    lit = nx * 0.55 + ny * 0.75
                    if lit < -0.45:
                        c = bowl[2]
                    elif lit < -0.10:
                        c = bowl[3]
                    elif lit < 0.25:
                        c = bowl[4]
                    elif lit < 0.62:
                        c = bowl[5]
                    else:
                        c = bowl[6]
                    if d_in > 0.64 and ny > 0.35:
                        c = bowl[4] if nx < 0.3 else bowl[3]
                    put(img, x, y, c)

    put(img, 10, 11, rim[5])
    put(img, 11, 11, rim[5])
    put(img, 17, 8, bowl[6])
    put(img, 18, 8, bowl[6])
    put(img, 19, 7, bowl[6])

    # 6. Saddlebag Leather Yoke Harness buckled across front beneath the blue rim
    hline(img, 5, 26, 14, strap[1])
    hline(img, 5, 15, 15, strap[3])
    hline(img, 16, 26, 15, strap[2])
    put(img, 5, 15, brass[4])
    put(img, 26, 15, brass[3])
    # Central yoke buckle joining the two saddlebags across the apron
    rect(img, 15, 15, 16, 17, strap[1])
    put(img, 15, 15, brass[4])
    put(img, 16, 15, brass[3])

    def draw_one_bag(x_center, global_darken=0):
        # Bulging leather pouch body (y=16..26, widest at y=20..24)
        for y in range(16, 27):
            if y <= 19 or y == 25:
                hw = 4
            elif y == 26:
                hw = 3
            else:
                hw = 5
            x0, x1 = x_center - hw, x_center + hw
            for x in range(x0, x1 + 1):
                is_edge = (
                    x == x0
                    or x == x1
                    or y == 26
                    or (y == 25 and abs(x - x_center) == 4)
                    or (y == 20 and abs(x - x_center) == 5)
                )
                if is_edge:
                    put(img, x, y, bag[0])
                else:
                    lx = (x - (x_center - 1.5)) / 4.5
                    ly = (y - 21.5) / 4.2
                    dist = math.sqrt(lx * lx + ly * ly)
                    idx = 6 - int(dist * 2.4) - global_darken
                    if x > x_center + 1 or y >= 24:
                        idx -= 1
                    idx = max(1, min(6, idx))
                    put(img, x, y, bag[idx])

        # Shadow directly beneath overhanging top leather flap (y=20)
        for x in range(x_center - 4, x_center + 5):
            if img.getpixel((x, 20)) != bag[0]:
                put(img, x, 20, bag[1])

        # Rounded overhanging leather flap (y=15..19)
        for y in range(15, 20):
            hw = 4 if y < 19 else 3
            x0, x1 = x_center - hw, x_center + hw
            for x in range(x0, x1 + 1):
                if y == 15 or x == x0 or x == x1 or y == 19:
                    put(img, x, y, bag[0])
                else:
                    if x <= x_center - 1 and y <= 17:
                        idx = 6 - global_darken
                    elif x <= x_center + 1 and y <= 17:
                        idx = 5 - global_darken
                    elif x <= x_center + 1:
                        idx = 4 - global_darken
                    else:
                        idx = 3 - global_darken
                    put(img, x, y, bag[max(2, min(6, idx))])
        put(img, x_center - 4, 19, bag[0])
        put(img, x_center + 4, 19, bag[0])

        # Vertical billet strap emerging below flap (y=19..25) with brass buckle (y=21..23)
        for y in range(19, 26):
            put(img, x_center, y, strap[2] if y < 24 else strap[1])
        put(img, x_center, 25, strap[0])

        bx0, by0 = x_center - 1, 21
        put(img, bx0, by0, brass[5])
        put(img, bx0 + 1, by0, brass[4])
        put(img, bx0 + 2, by0, brass[2])
        put(img, bx0, by0 + 1, brass[4])
        put(img, bx0 + 1, by0 + 1, strap[1])
        put(img, bx0 + 2, by0 + 1, brass[2])
        put(img, bx0, by0 + 2, brass[2])
        put(img, bx0 + 1, by0 + 2, brass[2])
        put(img, bx0 + 2, by0 + 2, brass[1])

    draw_one_bag(10, global_darken=0)
    draw_one_bag(21, global_darken=1)

    return img


def draw_coat_chest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = P["cedar"]
    body = P["wood"]
    wool = P["green"]
    brass = P["yellow"]
    sh0 = P["ink"][0]
    sh1 = P["pavement"][0]

    cx = 15.5

    # 1. Soft opaque contact shadow under oval cloak chest
    for y in range(26, 31):
        for x in range(2, 30):
            dx = (x - cx) / 13.8
            dy = (y - 27.2) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, sh0 if d < 0.72 else sh1)

    def lid_rim_y(x):
        nx = max(-1.0, min(1.0, (x - cx) / 13.8))
        return int(round(13.2 + 4.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    def base_bot_y(x):
        nx = max(-1.0, min(1.0, (x - cx) / 13.0))
        return int(round(22.2 + 5.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    # 2. Short oval lower chest body (x=3..28)
    stave_xs = {5, 8, 12, 19, 23, 26}
    for x in range(3, 29):
        y0 = lid_rim_y(x)
        y1 = base_bot_y(x)
        for y in range(y0, y1 + 1):
            if x == 3 or x == 28 or y == y1:
                put(img, x, y, body[0])
            elif y == y0 + 1:
                put(img, x, y, body[0] if x > 18 else body[1])
            elif y == y1 - 1:
                if x < 11:
                    put(img, x, y, body[5])
                elif x < 19:
                    put(img, x, y, body[4])
                elif x < 24:
                    put(img, x, y, body[2])
                else:
                    put(img, x, y, body[1])
            elif y == y1 - 2:
                put(img, x, y, body[1] if x < 20 else body[0])
            else:
                if x < 6:
                    idx = 3
                elif x < 11:
                    idx = 5
                elif x < 16:
                    idx = 4
                elif x < 21:
                    idx = 3
                elif x < 25:
                    idx = 2
                else:
                    idx = 1
                if x in stave_xs:
                    idx = max(1, idx - 1)
                put(img, x, y, body[idx])

    # 3. Domed oval lid covered in overlapping pinecone-shaped cedar scales
    def lid_top_y(x):
        nx = max(-1.0, min(1.0, (x - cx) / 13.8))
        return int(round(13.2 - 9.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    lid_mask = set()
    for x in range(2, 30):
        yt = lid_top_y(x)
        yb = lid_rim_y(x)
        for y in range(yt, yb + 1):
            lid_mask.add((x, y))
            put(img, x, y, cedar[2])

    rows = [
        (13.2, 0),
        (10.4, 2),
        (7.7, 0),
        (5.1, 2),
        (2.8, 0),
    ]

    for base_y, x_off in rows:
        for sx in range(1 + x_off, 31, 4):
            nx = (sx - cx) / 14.0
            curve_drop = int(round(2.4 * max(0.0, 1.0 - nx * nx)))
            sy = int(round(base_y + curve_drop))

            ny = (sy - 10.0) / 8.0
            light_val = -nx * 0.65 - ny * 0.55
            if light_val > 0.32:
                s_hi, s_mid, s_lo, s_edge = cedar[6], cedar[5], cedar[4], cedar[1]
            elif light_val > -0.08:
                s_hi, s_mid, s_lo, s_edge = cedar[5], cedar[4], cedar[3], cedar[0]
            elif light_val > -0.42:
                s_hi, s_mid, s_lo, s_edge = cedar[4], cedar[3], cedar[2], cedar[0]
            else:
                s_hi, s_mid, s_lo, s_edge = cedar[3], cedar[2], cedar[1], cedar[0]

            kernel = [
                (-1, 0, s_mid), (0, 0, s_mid), (1, 0, s_lo),
                (-2, 1, s_edge), (-1, 1, s_hi), (0, 1, s_mid), (1, 1, s_lo), (2, 1, s_edge),
                (-2, 2, s_edge), (-1, 2, s_hi), (0, 2, s_hi if light_val > 0 else s_mid), (1, 2, s_lo), (2, 2, s_edge),
                (-1, 3, s_edge), (0, 3, s_mid), (1, 3, s_edge),
                (0, 4, s_edge),
            ]
            for dx, dy, col in kernel:
                px, py = sx + dx, sy + dy
                if (px, py) in lid_mask:
                    put(img, px, py, col)

    # Clean cedar lid rim band & continuous outer dome outline
    for x in range(2, 30):
        yt = lid_top_y(x)
        yb = lid_rim_y(x)
        put(img, x, yt, cedar[0])
        if x == 2 or x == 29:
            vline(img, x, yt, yb, cedar[0])
        else:
            yt_prev = lid_top_y(x - 1) if x > 2 else yt
            yt_next = lid_top_y(x + 1) if x < 29 else yt
            for yy in range(yt, max(yt_prev, yt_next)):
                put(img, x, yy, cedar[0])

            rim_col = cedar[5] if x < 11 else (cedar[4] if x < 18 else (cedar[3] if x < 24 else cedar[2]))
            put(img, x, yb - 1, rim_col)
            put(img, x, yb, cedar[0])

    # 4. Corner of Green Wool Caught Beneath Brass Front Clasp
    shadow_pts = [
        (23, 19), (24, 20), (24, 21), (24, 22),
        (23, 23), (23, 24), (22, 25), (21, 26),
    ]
    for sx, sy in shadow_pts:
        put(img, sx, sy, body[0])

    wool_rows = {
        18: (15, 22),
        19: (15, 23),
        20: (16, 23),
        21: (16, 23),
        22: (17, 23),
        23: (17, 22),
        24: (18, 22),
        25: (19, 21),
    }
    for y, (wx0, wx1) in wool_rows.items():
        for x in range(wx0, wx1 + 1):
            if x == wx0 or x == wx1 or y == 25 or (y == 18 and x == wx1):
                put(img, x, y, wool[0])
            else:
                fold = (x - 16) - (y - 19) * 0.6
                if y == 18:
                    put(img, x, y, wool[1])
                elif x <= 17:
                    put(img, x, y, wool[2])
                elif 0.3 <= fold <= 2.2:
                    put(img, x, y, wool[5] if y <= 21 else wool[4])
                elif fold < 0.3:
                    put(img, x, y, wool[3])
                else:
                    put(img, x, y, wool[2])
    put(img, 20, 24, wool[4])
    put(img, 19, 23, wool[3])

    # 5. Brass Front Clasp overlapping lid seam & pinching green wool corner
    rect(img, 13, 15, 18, 18, brass[0])
    rect(img, 14, 16, 17, 18, brass[3])
    put(img, 14, 16, brass[5])
    put(img, 15, 16, brass[4])
    put(img, 14, 17, brass[4])
    put(img, 17, 17, brass[2])

    for y in range(18, 23):
        x0, x1 = (14, 17) if y == 22 else (13, 18)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 22 or (y == 21 and x in (13, 18)):
                put(img, x, y, brass[0])
            else:
                if x == 14 and y <= 20:
                    put(img, x, y, brass[5] if y == 18 else brass[4])
                elif x <= 15 and y <= 20:
                    put(img, x, y, brass[4])
                elif x == 17 or y == 21:
                    put(img, x, y, brass[2])
                else:
                    put(img, x, y, brass[3])

    put(img, 15, 19, brass[1])
    put(img, 15, 20, brass[0])
    put(img, 16, 20, brass[0])
    hline(img, 14, 17, 18, brass[1])
    put(img, 14, 18, brass[4])

    return img


def draw_hearth_rug():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    rust = P["brick"]
    red_acc = P["red"]
    fringe = P["cream"]
    sh0 = P["ink"][0]
    sh1 = P["pavement"][0]

    # Canoe paddle blade profile (x=2..42): narrow neck at left, broad paddle blade & tip at right
    profile = {}
    for x in range(2, 43):
        if x == 2:
            ty, by = 6, 9
        elif x <= 8:
            ty, by = (5, 9) if x <= 5 else (6, 9)
        elif x <= 10:
            ty, by = 5, 10
        elif x <= 12:
            ty, by = 4, 10
        elif x <= 14:
            ty, by = 3, 11
        elif x <= 17:
            ty, by = 2, 11
        elif x <= 21:
            ty, by = 2, 12
        elif x <= 34:
            ty, by = 1, 12
        elif x <= 37:
            ty, by = 2, 12
        elif x <= 39:
            ty, by = 3, 11
        elif x == 40:
            ty, by = 4, 11
        elif x == 41:
            ty, by = 4, 10
        else:
            ty, by = 5, 9
        profile[x] = (ty, by)

    # 1. Soft opaque floor contact shadow underneath thick rug & tip fringe
    for x, (ty, by) in profile.items():
        sy = min(15, by + 3)
        put(img, x, sy, sh0 if 16 <= x <= 38 else sh1)
        if by + 2 < 15:
            put(img, x, by + 2, sh0)

    for x in range(35, 46):
        if x <= 38:
            sy = 15
        elif x <= 41:
            sy = 14
        elif x <= 44:
            sy = 13
        else:
            sy = 11
        put(img, x, sy, sh1)

    # 2. Cream Fringe wrapping around the broad paddle tip (upper, right extremity, lower)
    upper_tassels = [
        [(35, 0, fringe[0]), (36, 0, fringe[5]), (36, 1, fringe[6])],
        [(37, 0, fringe[0]), (38, 0, fringe[6]), (38, 1, fringe[5]), (39, 0, fringe[0])],
        [(40, 1, fringe[5]), (40, 0, fringe[0]), (41, 1, fringe[6]), (41, 2, fringe[4])],
        [(42, 2, fringe[6]), (43, 2, fringe[5]), (43, 1, fringe[0]), (42, 1, fringe[0])],
    ]
    for pts in upper_tassels:
        for px, py, col in pts:
            put(img, px, py, col)

    right_fringe_rows = {
        3: [(42, fringe[4]), (43, fringe[6]), (44, fringe[5]), (45, fringe[0])],
        4: [(42, fringe[2]), (43, fringe[3]), (44, fringe[2]), (45, fringe[0])],
        5: [(43, fringe[5]), (44, fringe[6]), (45, fringe[5]), (46, fringe[0])],
        6: [(43, fringe[2]), (44, fringe[3]), (45, fringe[4]), (46, fringe[0])],
        7: [(43, fringe[5]), (44, fringe[6]), (45, fringe[5]), (46, fringe[0])],
        8: [(43, fringe[2]), (44, fringe[3]), (45, fringe[2]), (46, fringe[0])],
        9: [(43, fringe[4]), (44, fringe[5]), (45, fringe[4]), (46, fringe[0])],
        10: [(42, fringe[2]), (43, fringe[2]), (44, fringe[3]), (45, fringe[0])],
        11: [(41, fringe[4]), (42, fringe[5]), (43, fringe[4]), (44, fringe[3]), (45, fringe[0])],
        12: [(40, fringe[2]), (41, fringe[3]), (42, fringe[2]), (43, fringe[1]), (44, fringe[0])],
    }
    for fy, segs in right_fringe_rows.items():
        for fx, col in segs:
            put(img, fx, fy, col)

    for fx in range(35, 42):
        _, by = profile[fx]
        y_knot = by + 1
        y_hang = by + 2
        y_tip = min(15, by + 3)
        if fx % 2 == 1:
            put(img, fx, y_knot, fringe[5])
            put(img, fx, y_hang, fringe[4])
            put(img, fx, y_tip, fringe[0])
        else:
            put(img, fx, y_knot, fringe[2])
            put(img, fx, y_hang, fringe[1])
            put(img, fx, y_tip, fringe[0])

    # 3. Thick Rust-Red Wool Rug Top Plane + Front Pile Thickness
    for x, (ty, by) in profile.items():
        if x < 35:
            pile_col = rust[3] if (x < 22 and x % 2 == 0) else (rust[2] if x < 30 else rust[1])
            put(img, x, by + 1, pile_col)
            put(img, x, by + 2, rust[0])
        else:
            put(img, x, by, rust[1])

        for y in range(ty, by + 1):
            is_top_edge = (y == ty)
            is_left_cap = (x == 2) or (x == 3 and (y == ty or y == by))
            is_right_tip_seam = (
                (x == 42 and 5 <= y <= 9)
                or (x == 41 and y in (4, 10))
                or (x == 40 and y in (3, 11))
            )
            if is_top_edge or is_left_cap:
                put(img, x, y, rust[0])
            elif is_right_tip_seam:
                put(img, x, y, rust[1])
            elif y == ty + 1:
                if x < 32:
                    put(img, x, y, rust[6] if (x % 3 == 0 and x < 24) else rust[5])
                else:
                    put(img, x, y, rust[4])
            elif y == by:
                if x < 26:
                    put(img, x, y, rust[5] if x % 2 == 0 else rust[4])
                elif x < 36:
                    put(img, x, y, rust[4] if x % 2 == 0 else rust[3])
                else:
                    put(img, x, y, rust[2])
            elif y == by - 1 and (by - ty) >= 5:
                put(img, x, y, rust[2] if x > 24 else rust[3])
            elif y == ty + 2 and (by - ty) >= 7:
                put(img, x, y, rust[3] if x < 28 else rust[2])
            else:
                if x + y * 1.5 < 24:
                    base = rust[4] if (x + y) % 2 == 0 else red_acc[3]
                elif x + y * 1.5 < 38:
                    base = red_acc[3] if (x + y) % 3 != 0 else rust[4]
                else:
                    base = rust[3] if (x + y) % 2 == 0 else red_acc[2]

                if x % 4 == 0 and y % 2 == 1 and x < 33:
                    base = rust[5]
                elif x % 4 == 2 and y % 2 == 0 and x > 22:
                    base = rust[2]

                # Woven canoe-paddle central spine ridge
                if 10 <= x <= 37:
                    if y == 6 and x < 28:
                        base = rust[5]
                    elif y == 7:
                        base = rust[5] if x < 25 else rust[4]
                    elif y == 8 and (by - ty) >= 8:
                        base = rust[2] if x > 20 else rust[3]

                put(img, x, y, base)

    # Woven wool binding collar across the narrow neck
    for y in range(6, 9):
        put(img, 4, y, rust[5] if y < 8 else rust[4])
        put(img, 5, y, rust[2])
    put(img, 2, 10, rust[2])
    put(img, 2, 11, rust[0])

    return img


def validate_image(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Output directory required as sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-lodge-saddlebag-washstand", draw_washstand(), (32, 32)),
        ("fa-sprucecone-coat-chest", draw_coat_chest(), (32, 32)),
        ("fa-paddle-tail-hearth-rug", draw_hearth_rug(), (48, 16)),
    ]

    for sprite_id, img, expected_size in sprites:
        validate_image(sprite_id, img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()