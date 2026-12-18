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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and color is not None:
        img.putpixel((x, y), color)


def put_row(img, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            put(img, x0 + i, y, c)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def fill_ellipse_manual(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def draw_lighthouse_lens():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    T = PAL["teal"]
    Y = PAL["yellow"]
    CW = PAL["coolwhite"]
    AS = PAL["asphalt"]

    # 1. Soft 2-tone ground contact shadow (opaque pixels only)
    fill_ellipse_manual(img, 15.5, 27.6, 12.2, 2.7, AS[1])
    fill_ellipse_manual(img, 15.5, 27.6, 9.8, 1.9, AS[0])
    hline(img, 3, 7, 28, AS[0])
    hline(img, 24, 28, 28, AS[0])
    hline(img, 12, 19, 30, AS[1])
    hline(img, 13, 18, 30, AS[0])

    # 2. Left & Right Brass Tripod Feet (10 o'clock & 2 o'clock)
    put_row(img, 6, 23, [Y[0], Y[3], Y[2]])
    put_row(img, 5, 24, [Y[0], Y[4], Y[3], Y[1]])
    put_row(img, 4, 25, [Y[0], Y[5], Y[3], Y[0]])
    put_row(img, 3, 26, [Y[0], Y[4], Y[3], Y[2], Y[0]])
    put_row(img, 3, 27, [Y[0], Y[3], Y[2], Y[1], Y[0]])
    put_row(img, 3, 28, [Y[0], Y[0], Y[0], Y[0]])

    put_row(img, 23, 23, [Y[2], Y[3], Y[0]])
    put_row(img, 23, 24, [Y[1], Y[3], Y[3], Y[0]])
    put_row(img, 24, 25, [Y[0], Y[2], Y[3], Y[0]])
    put_row(img, 24, 26, [Y[0], Y[2], Y[3], Y[2], Y[0]])
    put_row(img, 24, 27, [Y[0], Y[1], Y[2], Y[1], Y[0]])
    put_row(img, 25, 28, [Y[0], Y[0], Y[0], Y[0]])

    # 3. Lower Brass Base Collar supporting the squat glass lens
    for x in range(6, 26):
        norm = (x - 15.5) / 9.5
        dy = int(round(2.0 * max(0.0, 1.0 - norm * norm)))
        yb = 22 + dy
        if x in (6, 25):
            put(img, x, yb, Y[0])
            put(img, x, yb + 1, Y[0])
            put(img, x, yb + 2, Y[0])
        else:
            if 9 <= x <= 12:
                c_top, c_mid = Y[5], Y[4]
            elif 7 <= x <= 8 or 13 <= x <= 16:
                c_top, c_mid = Y[4], Y[3]
            elif 17 <= x <= 20:
                c_top, c_mid = Y[3], Y[2]
            else:
                c_top, c_mid = Y[2], Y[1]
            put(img, x, yb, c_top)
            put(img, x, yb + 1, c_mid)
            put(img, x, yb + 2, Y[0])

    # 4. Squat Sea-Green Glass Barrel with 3 Broad Horizontal Prisms across front
    for base_y in range(10, 22):
        if 13 <= base_y <= 18:
            x_min, x_max = 4, 27
        elif base_y in (11, 12, 19, 20):
            x_min, x_max = 5, 26
        else:
            x_min, x_max = 6, 25

        band = (base_y - 10) // 4  # 0, 1, 2 (three broad 4px horizontal prism bands)
        row = (base_y - 10) % 4

        for x in range(x_min, x_max + 1):
            norm = max(-1.0, min(1.0, (x - 15.5) / 11.5))
            dy = int(round(2.2 * (1.0 - norm * norm)))
            py = base_y + dy

            if x == x_min or x == x_max:
                put(img, x, py, T[0])
                continue
            if base_y == 21:
                put(img, x, py, T[1] if 9 <= x <= 14 else T[0])
                continue

            if row == 0:
                # Upper prism ridge catchlight
                if (8 <= x <= 13 and band == 1) or (9 <= x <= 12):
                    c = CW[5]
                elif 6 <= x <= 17:
                    c = T[5]
                elif 18 <= x <= 21:
                    c = T[4]
                elif 22 <= x <= 24:
                    c = T[3]
                else:
                    c = T[2]
            elif row == 1:
                # Broad refractive prism face
                if band == 1:
                    if 9 <= x <= 14:
                        c = T[5]
                    elif 6 <= x <= 19:
                        c = T[4]
                    elif 20 <= x <= 23:
                        c = T[3]
                    else:
                        c = T[2]
                else:
                    if 8 <= x <= 14:
                        c = T[4]
                    elif 6 <= x <= 19:
                        c = T[3]
                    elif x == 22:
                        c = T[3]
                    elif 20 <= x <= 24:
                        c = T[2]
                    else:
                        c = T[1]
            elif row == 2:
                # Lower prism gradient
                if 8 <= x <= 13:
                    c = T[3]
                elif 6 <= x <= 18:
                    c = T[2]
                elif 19 <= x <= 23:
                    c = T[1]
                else:
                    c = T[0]
            else:
                # Deep horizontal prism groove separating broad prisms
                c = T[1] if 9 <= x <= 15 else T[0]

            put(img, x, py, c)

    # Outline barrel shoulder adjustments where width steps by 1px
    for x in (4, 27):
        norm = max(-1.0, min(1.0, (x - 15.5) / 11.5))
        dy = int(round(2.2 * (1.0 - norm * norm)))
        put(img, x, 13 + dy, T[0])
        put(img, x, 18 + dy, T[0])

    # 5. Front-Center Brass Foot (6 o'clock, in front of lower brass collar)
    put_row(img, 14, 24, [Y[0], Y[4], Y[3], Y[0]])
    put_row(img, 14, 25, [Y[0], Y[5], Y[3], Y[0]])
    put_row(img, 14, 26, [Y[0], Y[4], Y[2], Y[0]])
    put_row(img, 13, 27, [Y[0], Y[5], Y[4], Y[3], Y[2], Y[0]])
    put_row(img, 13, 28, [Y[0], Y[4], Y[3], Y[2], Y[1], Y[0]])
    put_row(img, 13, 29, [Y[0], Y[0], Y[0], Y[0], Y[0], Y[0]])

    # 6. Upper Brass Mounting Rim (3/4 ellipse collar below stepped dome)
    for x in range(5, 27):
        norm = max(-1.0, min(1.0, (x - 15.5) / 10.5))
        dy = int(round(2.2 * (1.0 - norm * norm)))
        yt = 9 + dy
        if x in (5, 26):
            put(img, x, yt, Y[0])
            put(img, x, yt + 1, Y[0])
        else:
            if 8 <= x <= 13:
                ct, cb = Y[5], Y[3]
            elif 6 <= x <= 7 or 14 <= x <= 18:
                ct, cb = Y[4], Y[2]
            elif 19 <= x <= 22:
                ct, cb = Y[3], Y[1]
            else:
                ct, cb = Y[2], Y[0]
            put(img, x, yt, ct)
            put(img, x, yt + 1, cb)
            put(img, x, yt + 2, Y[0])

    # 7. Stepped Sea-Green Glass Dome on Top (3 concentric elliptical 3/4 steps)
    def draw_dome_tier(cx, cy_bot, rx, ry, wall_h):
        x0 = int(math.floor(cx - rx))
        x1 = int(math.ceil(cx + rx))
        # Vertical step wall & bottom step seam
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            if abs(nx) > 1.0:
                continue
            y_front = int(round(cy_bot + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            y_top_front = y_front - wall_h
            if abs(nx) > 0.88:
                for yy in range(y_top_front, y_front + 1):
                    put(img, x, yy, T[0])
            else:
                put(img, x, y_front, T[0])
                for yy in range(y_top_front, y_front):
                    if -0.55 <= nx <= -0.15:
                        wc = CW[5] if yy == y_top_front else T[5]
                    elif -0.88 <= nx < -0.55 or -0.15 < nx <= 0.25:
                        wc = T[4]
                    elif 0.25 < nx <= 0.60:
                        wc = T[3]
                    else:
                        wc = T[2]
                    put(img, x, yy, wc)

        # Top elliptical terrace plane of this step
        cy_top = cy_bot - wall_h
        y_start = int(math.floor(cy_top - ry - 1))
        y_end = int(math.ceil(cy_top + ry + 1))
        for y in range(y_start, y_end + 1):
            for x in range(x0 - 1, x1 + 2):
                dx = (x - cx) / rx
                dy = (y - cy_top) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Check if on outer edge of top plane
                    edge = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        edx = (x + ox - cx) / rx
                        edy = (y + oy - cy_top) / ry
                        if edx * edx + edy * edy > 1.0:
                            edge = True
                            break
                    if edge and dy <= 0.35:
                        put(img, x, y, T[0])
                    elif edge and dy > 0.35:
                        # Front step ridge catchlight
                        put(img, x, y, CW[5] if -0.55 <= dx <= 0.05 else (T[5] if dx < 0.45 else T[3]))
                    else:
                        light = -dx * 0.65 - dy * 0.45
                        if light > 0.32:
                            put(img, x, y, CW[5])
                        elif light > 0.02:
                            put(img, x, y, T[5])
                        elif light > -0.32:
                            put(img, x, y, T[4])
                        else:
                            put(img, x, y, T[3])

    draw_dome_tier(15.5, 9.2, 9.2, 2.3, 2)
    draw_dome_tier(15.5, 6.6, 6.6, 1.7, 2)
    draw_dome_tier(15.5, 4.2, 4.0, 1.1, 1)

    # Small brass crown finial on apex of stepped dome
    put_row(img, 15, 1, [Y[0], Y[0]])
    put_row(img, 14, 2, [Y[0], Y[5], Y[3], Y[0]])
    put_row(img, 14, 3, [Y[0], Y[3], Y[1], Y[0]])

    return img


def draw_dock_sack_truck():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    S = PAL["steel"]
    K = PAL["kuro"]
    AS = PAL["asphalt"]

    # 1. Ground Contact Shadow under wheels and broad iron toe
    fill_rect(img, 3, 26, 8, 28, AS[1])
    fill_rect(img, 4, 27, 7, 28, AS[0])
    fill_rect(img, 23, 26, 28, 28, AS[1])
    fill_rect(img, 24, 27, 27, 28, AS[0])
    fill_rect(img, 6, 28, 25, 30, AS[1])
    fill_rect(img, 8, 29, 23, 30, AS[0])
    put(img, 6, 30, None)
    put(img, 25, 30, None)
    img.putpixel((6, 30), (0, 0, 0, 0))
    img.putpixel((25, 30), (0, 0, 0, 0))

    # 2. Rear Iron Axle Bar between the two black wheels
    hline(img, 6, 25, 20, S[0])
    hline(img, 6, 16, 21, S[3])
    hline(img, 17, 25, 21, S[2])
    hline(img, 6, 25, 22, S[0])

    # 3. Left & Right Black Wheels (3/4 tire tread + outer iron hubcaps)
    # Left wheel (x: 3..7, y: 17..27) + hubcap (x: 2..3, y: 20..23)
    hline(img, 4, 6, 17, K[0])
    put_row(img, 3, 18, [K[0], K[4], K[4], K[3], K[0]])
    put_row(img, 3, 19, [K[0], K[3], K[4], K[3], K[0]])
    put_row(img, 3, 20, [K[0], K[2], K[2], K[1], K[0]])
    put_row(img, 3, 21, [K[0], K[3], K[3], K[2], K[0]])
    put_row(img, 3, 22, [K[0], K[3], K[2], K[2], K[0]])
    put_row(img, 3, 23, [K[0], K[1], K[2], K[1], K[0]])
    put_row(img, 3, 24, [K[0], K[2], K[2], K[1], K[0]])
    put_row(img, 3, 25, [K[0], K[2], K[1], K[1], K[0]])
    put_row(img, 3, 26, [K[0], K[1], K[1], K[1], K[0]])
    hline(img, 4, 6, 27, K[0])
    put_row(img, 2, 20, [S[0], S[0]])
    put_row(img, 2, 21, [S[0], S[5]])
    put_row(img, 2, 22, [S[0], S[2]])
    put_row(img, 2, 23, [S[0], S[0]])

    # Right wheel (x: 24..28, y: 17..27) + hubcap (x: 28..29, y: 20..23)
    hline(img, 25, 27, 17, K[0])
    put_row(img, 24, 18, [K[0], K[3], K[4], K[3], K[0]])
    put_row(img, 24, 19, [K[0], K[3], K[3], K[2], K[0]])
    put_row(img, 24, 20, [K[0], K[2], K[1], K[1], K[0]])
    put_row(img, 24, 21, [K[0], K[3], K[2], K[1], K[0]])
    put_row(img, 24, 22, [K[0], K[2], K[2], K[1], K[0]])
    put_row(img, 24, 23, [K[0], K[1], K[1], K[1], K[0]])
    put_row(img, 24, 24, [K[0], K[2], K[2], K[1], K[0]])
    put_row(img, 24, 25, [K[0], K[1], K[1], K[1], K[0]])
    put_row(img, 24, 26, [K[0], K[1], K[1], K[1], K[0]])
    hline(img, 25, 27, 27, K[0])
    put_row(img, 28, 20, [S[0], S[0]])
    put_row(img, 28, 21, [S[4], S[0]])
    put_row(img, 28, 22, [S[2], S[0]])
    put_row(img, 28, 23, [S[0], S[0]])

    # 4. Tilted Slatted Oak Back (side stiles + 3 3/4 cross-slats with open gaps)
    # Upper half of oak side rails (y: 8..13, x: 9..12 and 19..22)
    for y in range(8, 14):
        put_row(img, 9, y, [W[0], W[6], W[4], W[0]])
        put_row(img, 19, y, [W[0], W[5], W[3], W[0]])

    # Lower half of oak side rails widening 1px forward for tilted perspective (y: 14..22)
    for y in range(14, 23):
        put_row(img, 8, y, [W[0], W[6], W[5], W[3], W[0]])
        put_row(img, 19, y, [W[0], W[5], W[4], W[2], W[0]])

    # Slat 1 (Top oak crossbar, y: 8..11, x: 9..22)
    hline(img, 9, 22, 8, W[0])
    put(img, 9, 9, W[0])
    hline(img, 10, 16, 9, C[5])
    hline(img, 17, 21, 9, W[6])
    put(img, 22, 9, W[0])
    put(img, 9, 10, W[0])
    hline(img, 10, 15, 10, W[5])
    hline(img, 16, 21, 10, W[4])
    put(img, 10, 10, S[5])  # Left bolt
    put(img, 21, 10, S[4])  # Right bolt
    put(img, 22, 10, W[0])
    hline(img, 12, 19, 11, W[0])
    put_row(img, 10, 11, [W[3], W[2]])
    put_row(img, 20, 11, [W[2], W[2]])
    # y=12 stays open gap at x: 13..18

    # Slat 2 (Middle oak crossbar, y: 13..16, x: 8..23)
    hline(img, 12, 19, 13, W[0])
    put(img, 8, 13, W[0])
    put_row(img, 9, 13, [W[0], W[3], W[3]])
    put_row(img, 20, 13, [W[2], W[2], W[0]])
    put(img, 23, 13, W[0])
    put(img, 8, 14, W[0])
    hline(img, 9, 16, 14, C[5])
    hline(img, 17, 22, 14, W[6])
    put(img, 23, 14, W[0])
    put(img, 8, 15, W[0])
    hline(img, 9, 15, 15, W[5])
    hline(img, 16, 22, 15, W[4])
    put(img, 10, 15, S[5])
    put(img, 21, 15, S[4])
    put(img, 23, 15, W[0])
    hline(img, 12, 19, 16, W[0])
    put_row(img, 9, 16, [W[3], W[3], W[2]])
    put_row(img, 20, 16, [W[2], W[2], W[1]])
    # y=17 stays open gap at x: 13..18

    # Slat 3 (Lower oak crossbar, y: 18..21, x: 8..23)
    hline(img, 12, 19, 18, W[0])
    put_row(img, 9, 18, [W[3], W[3], W[2]])
    put_row(img, 20, 18, [W[2], W[2], W[1]])
    put(img, 8, 19, W[0])
    hline(img, 9, 16, 19, C[5])
    hline(img, 17, 22, 19, W[6])
    put(img, 23, 19, W[0])
    put(img, 8, 20, W[0])
    hline(img, 9, 15, 20, W[5])
    hline(img, 16, 22, 20, W[3])
    put(img, 10, 20, S[5])
    put(img, 21, 20, S[4])
    put(img, 23, 20, W[0])
    hline(img, 8, 23, 21, W[0])

    # 5. Two Curved Oak Grips rising and hooking above the slatted back (y: 1..8)
    # Left curved oak grip
    put_row(img, 5, 1, [W[0], W[0], W[0], W[0]])
    put_row(img, 3, 2, [W[0], W[0], C[5], C[5], C[5], W[6], W[0]])
    put_row(img, 2, 3, [W[0], C[5], W[6], W[5], W[4], W[5], W[6], C[5], W[0]])
    put_row(img, 2, 4, [W[0], W[5], W[3], W[0], W[0], W[3], W[5], W[6], W[0]])
    put_row(img, 2, 5, [W[0], W[4], W[2], W[0]])
    put_row(img, 8, 5, [W[0], W[5], W[6], W[0]])
    put_row(img, 3, 6, [W[0], W[0]])
    put_row(img, 8, 6, [W[0], W[5], W[6], W[4], W[0]])
    put_row(img, 9, 7, [W[0], W[6], W[5], W[0]])
    put_row(img, 10, 8, [W[6], W[4]])

    # Right curved oak grip
    put_row(img, 23, 1, [W[0], W[0], W[0], W[0]])
    put_row(img, 22, 2, [W[0], C[5], C[5], W[6], W[5], W[0], W[0]])
    put_row(img, 21, 3, [W[0], C[5], W[6], W[5], W[4], W[4], W[5], W[4], W[0]])
    put_row(img, 21, 4, [W[0], W[6], W[4], W[2], W[0], W[0], W[4], W[3], W[0]])
    put_row(img, 20, 5, [W[0], W[5], W[4], W[0]])
    put_row(img, 26, 5, [W[0], W[3], W[2], W[0]])
    put_row(img, 19, 6, [W[0], W[5], W[5], W[3], W[0]])
    put_row(img, 27, 6, [W[0], W[0]])
    put_row(img, 19, 7, [W[0], W[5], W[3], W[0]])
    put_row(img, 20, 8, [W[5], W[3]])

    # 6. Broad Iron Toe resting flat on the ground between its black wheels (y: 21..29, x: 7..24)
    # Iron L-brackets joining oak rails to broad iron toe
    put_row(img, 8, 22, [S[0], S[5], S[4], S[0]])
    put_row(img, 20, 22, [S[0], S[4], S[2], S[0]])
    hline(img, 12, 19, 22, S[0])

    # Top plane of broad iron toe (y: 23..26) + bright front bevel (y: 27) + thick lip (y: 28..29)
    put(img, 8, 23, S[0])
    hline(img, 9, 16, 23, S[5])
    hline(img, 17, 22, 23, S[4])
    put(img, 10, 23, S[6])
    put(img, 21, 23, S[5])
    put(img, 23, 23, S[0])

    for y in range(24, 27):
        put(img, 7, y, S[0])
        put(img, 8, y, S[5])
        hline(img, 9, 15, y, S[4] if y == 26 else S[5])
        hline(img, 16, 21, y, S[4] if y == 24 else S[3])
        put(img, 22, y, S[3])
        put(img, 23, y, S[2])
        put(img, 24, y, S[0])

    # Scuffed steel highlight streaks on toe plate top plane
    hline(img, 11, 14, 25, S[6])
    hline(img, 17, 19, 25, S[5])

    # Beveled front nose ridge & ground-contact iron lip
    put(img, 7, 27, S[0])
    hline(img, 8, 17, 27, S[6])
    hline(img, 18, 23, 27, S[5])
    put(img, 24, 27, S[0])

    put(img, 7, 28, S[0])
    hline(img, 8, 15, 28, S[3])
    hline(img, 16, 23, 28, S[2])
    put(img, 24, 28, S[0])

    hline(img, 7, 24, 29, S[0])

    return img


def draw_cargo_platform_scale():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    S = PAL["steel"]
    Y = PAL["yellow"]
    AS = PAL["asphalt"]

    # 1. Soft 2-tone Contact Shadow under low iron weighing platform
    fill_rect(img, 3, 28, 43, 29, AS[1])
    fill_rect(img, 4, 28, 42, 29, AS[0])
    hline(img, 4, 42, 30, AS[1])
    hline(img, 5, 9, 30, AS[0])
    hline(img, 37, 41, 30, AS[0])

    # 2. Rear Lever Neck Housing behind platform edge (x: 10..19, y: 13..15)
    hline(img, 11, 18, 13, S[0])
    put(img, 10, 14, S[0])
    hline(img, 11, 15, 14, S[4])
    hline(img, 16, 18, 14, S[2])
    put(img, 19, 14, S[0])

    # 3. Low Iron Weighing Platform with Ribbed Top (x: 4..42, y: 15..29)
    # Rear top outline & rim
    hline(img, 5, 41, 15, S[0])
    put(img, 4, 16, S[0])
    hline(img, 5, 27, 16, S[5])
    hline(img, 28, 41, 16, S[4])
    put(img, 42, 16, S[0])

    # Recessed floating-deck gap around inner weighing plate
    put_row(img, 4, 17, [S[0], S[5]])
    hline(img, 6, 40, 17, S[0])
    put_row(img, 41, 17, [S[2], S[0]])

    # Floating inner deck plate with 8 crisp raised cast-iron ribs (y: 18..23, x: 7..39)
    rib_xs = (8, 12, 16, 20, 24, 28, 32, 36)
    for y in range(18, 23):
        put_row(img, 4, y, [S[0], S[5], S[0]])
        for x in range(7, 40):
            base_c = S[4] if (y == 18 and x <= 25) else (S[3] if x <= 26 else S[2])
            put(img, x, y, base_c)
        for rx in rib_xs:
            if y == 18:
                top_c = S[6] if rx <= 28 else S[5]
            else:
                top_c = S[5] if rx <= 28 else S[4]
            put(img, rx, y, top_c)
            put(img, rx + 1, y, S[1])
        put_row(img, 40, y, [S[0], S[2], S[0]])

    # Front notched edge of ribbed deck + front seam (y: 23)
    put_row(img, 4, 23, [S[0], S[5], S[0]])
    hline(img, 7, 39, 23, S[1])
    for rx in rib_xs:
        put(img, rx, 23, S[6] if rx <= 24 else S[5])
        put(img, rx + 1, 23, S[0])
    put_row(img, 40, 23, [S[0], S[2], S[0]])

    # Front outer frame top bevel (y: 24)
    put(img, 4, 24, S[0])
    hline(img, 5, 19, 24, S[6])
    hline(img, 20, 31, 24, S[5])
    hline(img, 32, 41, 24, S[4])
    put(img, 42, 24, S[0])

    # Low Cast-Iron Front Skirt & Corner Feet (y: 25..29)
    put(img, 4, 25, S[0])
    hline(img, 5, 24, 25, S[3])
    hline(img, 25, 41, 25, S[2])
    put(img, 6, 25, S[5])
    put(img, 40, 25, S[4])
    put(img, 42, 25, S[0])

    put(img, 4, 26, S[0])
    hline(img, 5, 8, 26, S[3])
    hline(img, 9, 37, 26, S[1])
    # Small brass builder's badge on front iron skirt
    put_row(img, 21, 26, [Y[4], Y[3], Y[3], Y[2], Y[1]])
    hline(img, 38, 41, 26, S[2])
    put(img, 42, 26, S[0])

    hline(img, 4, 42, 27, S[0])

    # Front-left and front-right low iron feet
    put_row(img, 4, 28, [S[0], S[4], S[3], S[3], S[2], S[0]])
    hline(img, 4, 9, 29, S[0])
    put_row(img, 37, 28, [S[0], S[3], S[2], S[2], S[1], S[0]])
    hline(img, 37, 42, 29, S[0])

    # 4. Rear Cast-Iron Upright Pillar & Yoke Head (x: 11..18, y: 2..15)
    for y in range(5, 16):
        flute = S[1] if 9 <= y <= 13 else S[3]
        put_row(img, 12, y, [S[0], S[5], S[4], flute, S[2], S[0]])
    hline(img, 13, 17, 16, S[1])

    # Upright fulcrum cap (3/4 top plane visible at y=3)
    hline(img, 12, 17, 2, S[0])
    put_row(img, 11, 3, [S[0], S[6], S[6], S[5], S[5], S[4], S[4], S[0]])
    put_row(img, 11, 4, [S[0], S[4], S[4], S[3], S[3], S[2], S[2], S[0]])
    put_row(img, 11, 5, [S[0], S[3], S[2], S[2], S[2], S[1], S[1], S[0]])

    # Steelyard pull-rod connecting left beam arm to rear lever neck (x: 9..10, y: 8..14)
    vline(img, 9, 8, 14, S[4])
    vline(img, 10, 8, 14, S[0])

    # 5. Long Brass Balance Beam carried by rear upright (x: 4..45, y: 4..12)
    # Main graduated brass beam bar (x: 7..44, y: 5..8)
    hline(img, 7, 44, 5, Y[0])
    for x in range(7, 44):
        if x in (19, 21, 23, 35, 37, 39, 41):
            top_c = Y[1]  # Graduation scale tick marks
        elif x <= 24:
            top_c = Y[5] if x % 2 == 0 else Y[4]
        else:
            top_c = Y[4]
        mid_c = Y[3] if x <= 34 else Y[2]
        put(img, x, 6, top_c)
        put(img, x, 7, mid_c)
    put(img, 44, 6, Y[0])
    put(img, 44, 7, Y[4])
    put(img, 45, 7, Y[0])
    hline(img, 7, 44, 8, Y[0])

    # Upright fulcrum bracket cheeks clamping pivot pin at x: 13..16
    put_row(img, 13, 6, [S[0], Y[5], Y[4], S[0]])
    put_row(img, 13, 7, [S[3], Y[4], Y[2], S[1]])
    put_row(img, 13, 8, [S[0], S[2], S[1], S[0]])

    # Rounded brass counterweight ball on left arm tip (x: 4..8, y: 4..9)
    hline(img, 5, 7, 4, Y[0])
    put_row(img, 4, 5, [Y[0], Y[5], Y[4], Y[3], Y[0]])
    put_row(img, 4, 6, [Y[0], Y[5], Y[4], Y[2], Y[0]])
    put_row(img, 4, 7, [Y[0], Y[4], Y[3], Y[2], Y[0]])
    put_row(img, 4, 8, [Y[0], Y[2], Y[2], Y[1], Y[0]])
    hline(img, 5, 7, 9, Y[0])

    # Hanging small brass tip hanger & disc at far right of long beam (x: 42..45, y: 9..12)
    put_row(img, 43, 9, [Y[4], Y[0]])
    put_row(img, 42, 10, [Y[0], Y[5], Y[4], Y[0]])
    put_row(img, 42, 11, [Y[0], Y[3], Y[2], Y[0]])
    hline(img, 42, 45, 12, Y[0])

    # 6. Chunky Sliding Weight on the long brass balance beam (x: 25..33, y: 1..10)
    # Brass locking thumbscrew on top
    put_row(img, 28, 1, [Y[0], Y[5], Y[0]])
    put_row(img, 28, 2, [Y[0], Y[3], Y[0]])
    # Top outline & 3/4 top plane of chunky iron/brass poise block
    put_row(img, 26, 3, [S[0], S[0], S[0], Y[2], S[0], S[0], S[0]])
    put_row(img, 25, 4, [S[0], S[5], S[5], S[5], S[5], S[4], S[4], S[4], S[0]])
    put_row(img, 25, 5, [S[0], S[6], S[6], S[6], S[5], S[5], S[5], S[4], S[0]])
    # Open reading window showing graduated brass beam & index notch inside
    put_row(img, 25, 6, [S[0], S[4], S[0], Y[5], Y[1], Y[4], S[0], S[2], S[0]])
    put_row(img, 25, 7, [S[0], S[3], S[0], Y[3], Y[5], Y[3], S[0], S[2], S[0]])
    # Heavy lower poise block hanging beneath beam
    put_row(img, 25, 8, [S[0], S[4], S[3], S[3], Y[5], S[2], S[2], S[2], S[0]])
    put_row(img, 25, 9, [S[0], S[2], S[2], S[2], S[1], S[1], S[1], S[1], S[0]])
    hline(img, 26, 32, 10, S[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lighthouse-lens", (32, 32), draw_lighthouse_lens()),
        ("fa-dock-sack-truck", (32, 32), draw_dock_sack_truck()),
        ("fa-cargo-platform-scale", (48, 32), draw_cargo_platform_scale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()